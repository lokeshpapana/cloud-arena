package com.cloudarena.tank;

import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.Socket;
import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.security.SecureRandom;
import java.util.Base64;
import javax.net.ssl.SSLSocket;
import javax.net.ssl.SSLSocketFactory;

public class WebSocketClient {
    public interface Listener {
        void onOpen();
        void onMessage(String text);
        void onClose(int code, String reason);
        void onError(Exception ex);
    }

    private final URI uri;
    private final Listener listener;
    private Socket socket;
    private InputStream in;
    private OutputStream out;
    private Thread readThread;
    private volatile boolean isConnected = false;
    private final SecureRandom random = new SecureRandom();

    public WebSocketClient(URI uri, Listener listener) {
        this.uri = uri;
        this.listener = listener;
    }

    public synchronized void connect() {
        if (isConnected) return;
        new Thread(this::runConnection).start();
    }

    private void runConnection() {
        try {
            String host = uri.getHost();
            int port = uri.getPort();
            boolean isSecure = "wss".equalsIgnoreCase(uri.getScheme()) || "https".equalsIgnoreCase(uri.getScheme());
            if (port <= 0) {
                port = isSecure ? 443 : 80;
            }

            if (isSecure) {
                SSLSocketFactory factory = (SSLSocketFactory) SSLSocketFactory.getDefault();
                SSLSocket sslSocket = (SSLSocket) factory.createSocket(host, port);
                sslSocket.startHandshake();
                socket = sslSocket;
            } else {
                socket = new Socket(host, port);
            }

            socket.setTcpNoDelay(true);
            in = socket.getInputStream();
            out = socket.getOutputStream();

            // Perform RFC 6455 Handshake
            byte[] nonce = new byte[16];
            random.nextBytes(nonce);
            String clientKey = Base64.getEncoder().encodeToString(nonce);

            String path = uri.getRawPath();
            if (path == null || path.isEmpty()) path = "/";
            if (uri.getRawQuery() != null) path += "?" + uri.getRawQuery();

            String handshake = "GET " + path + " HTTP/1.1\r\n" +
                    "Host: " + host + (port != 80 && port != 443 ? ":" + port : "") + "\r\n" +
                    "Upgrade: websocket\r\n" +
                    "Connection: Upgrade\r\n" +
                    "Sec-WebSocket-Key: " + clientKey + "\r\n" +
                    "Sec-WebSocket-Version: 13\r\n" +
                    "User-Agent: CloudArena-Android/1.0\r\n\r\n";

            out.write(handshake.getBytes(StandardCharsets.US_ASCII));
            out.flush();

            // Read handshake response
            String statusLine = readLine(in);
            if (statusLine == null || !statusLine.contains("101")) {
                throw new Exception("Handshake failed. Response: " + statusLine);
            }

            // Consume remaining headers
            String header;
            while ((header = readLine(in)) != null && !header.isEmpty()) {
                // Header line consumed
            }

            isConnected = true;
            if (listener != null) listener.onOpen();

            // Frame reading loop
            readFrames();

        } catch (Exception e) {
            closeSocket();
            if (listener != null) listener.onError(e);
        }
    }

    private void readFrames() throws Exception {
        while (isConnected && socket != null && !socket.isClosed()) {
            int b1 = in.read();
            if (b1 == -1) break;

            int opcode = b1 & 0x0F;
            int b2 = in.read();
            if (b2 == -1) break;

            boolean masked = (b2 & 0x80) != 0;
            long payloadLen = b2 & 0x7F;

            if (payloadLen == 126) {
                int b3 = in.read();
                int b4 = in.read();
                payloadLen = ((b3 & 0xFF) << 8) | (b4 & 0xFF);
            } else if (payloadLen == 127) {
                payloadLen = 0;
                for (int i = 0; i < 8; i++) {
                    payloadLen = (payloadLen << 8) | (in.read() & 0xFF);
                }
            }

            byte[] maskKey = null;
            if (masked) {
                maskKey = new byte[4];
                readFully(in, maskKey);
            }

            byte[] payload = new byte[(int) payloadLen];
            readFully(in, payload);

            if (masked && maskKey != null) {
                for (int i = 0; i < payload.length; i++) {
                    payload[i] ^= maskKey[i % 4];
                }
            }

            if (opcode == 0x1) { // Text frame
                String text = new String(payload, StandardCharsets.UTF_8);
                if (listener != null) listener.onMessage(text);
            } else if (opcode == 0x8) { // Close frame
                int code = payload.length >= 2 ? (((payload[0] & 0xFF) << 8) | (payload[1] & 0xFF)) : 1000;
                if (listener != null) listener.onClose(code, "Server closed");
                break;
            } else if (opcode == 0x9) { // Ping
                sendPong(payload);
            }
        }
        closeSocket();
    }

    public synchronized void send(String text) {
        if (!isConnected || out == null) return;
        try {
            byte[] payload = text.getBytes(StandardCharsets.UTF_8);
            ByteArrayOutputStream frame = new ByteArrayOutputStream();

            frame.write(0x81); // FIN = 1, Text = 0x1

            byte[] mask = new byte[4];
            random.nextBytes(mask);

            if (payload.length <= 125) {
                frame.write(0x80 | payload.length);
            } else if (payload.length <= 65535) {
                frame.write(0x80 | 126);
                frame.write((payload.length >> 8) & 0xFF);
                frame.write(payload.length & 0xFF);
            } else {
                frame.write(0x80 | 127);
                for (int i = 7; i >= 0; i--) {
                    frame.write((int) ((payload.length >> (8 * i)) & 0xFF));
                }
            }

            frame.write(mask);

            byte[] maskedPayload = new byte[payload.length];
            for (int i = 0; i < payload.length; i++) {
                maskedPayload[i] = (byte) (payload[i] ^ mask[i % 4]);
            }
            frame.write(maskedPayload);

            out.write(frame.toByteArray());
            out.flush();
        } catch (Exception e) {
            closeSocket();
            if (listener != null) listener.onError(e);
        }
    }

    private synchronized void sendPong(byte[] appData) {
        if (!isConnected || out == null) return;
        try {
            ByteArrayOutputStream frame = new ByteArrayOutputStream();
            frame.write(0x8A); // FIN = 1, Pong = 0xA
            frame.write(0x80 | (appData.length & 0x7F));
            byte[] mask = new byte[4];
            random.nextBytes(mask);
            frame.write(mask);
            for (int i = 0; i < appData.length; i++) {
                frame.write(appData[i] ^ mask[i % 4]);
            }
            out.write(frame.toByteArray());
            out.flush();
        } catch (Exception ignored) {}
    }

    public synchronized void close() {
        isConnected = false;
        closeSocket();
    }

    private void closeSocket() {
        isConnected = false;
        try {
            if (socket != null && !socket.isClosed()) socket.close();
        } catch (Exception ignored) {}
    }

    public boolean isOpen() {
        return isConnected && socket != null && !socket.isClosed();
    }

    private static String readLine(InputStream is) throws Exception {
        ByteArrayOutputStream baos = new ByteArrayOutputStream();
        int b;
        while ((b = is.read()) != -1) {
            if (b == '\n') break;
            if (b != '\r') baos.write(b);
        }
        if (b == -1 && baos.size() == 0) return null;
        return baos.toString(StandardCharsets.US_ASCII.name());
    }

    private static void readFully(InputStream is, byte[] b) throws Exception {
        int offset = 0;
        while (offset < b.length) {
            int count = is.read(b, offset, b.length - offset);
            if (count == -1) throw new Exception("Unexpected EOF in WebSocket stream");
            offset += count;
        }
    }
}
