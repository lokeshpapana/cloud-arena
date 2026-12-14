package com.cloudarena.tank;

import android.app.Activity;
import android.graphics.Color;
import android.graphics.Typeface;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowManager;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.TextView;
import android.widget.Toast;

import org.json.JSONObject;
import java.net.URI;
import java.util.UUID;

public class MainActivity extends Activity implements ArenaView.InputCallback, WebSocketClient.Listener {
    private ArenaView arenaView;
    private EditText etServerUrl;
    private EditText etRoomId;
    private EditText etNickname;
    private Button btnConnect;
    private Button btnCreateRoom;
    private TextView tvStatus;

    private WebSocketClient client;
    private final Handler mainHandler = new Handler(Looper.getMainLooper());
    private String myPlayerId = "android_" + UUID.randomUUID().toString().substring(0, 6);
    private boolean isConnected = false;
    private int inputSeq = 0;
    private long lastPingTime = 0;
    private int pingMs = 0;
    private int msgsSent = 0;
    private int msgsRecv = 0;

    private final Runnable pingRunnable = new Runnable() {
        @Override
        public void run() {
            if (isConnected && client != null && client.isOpen()) {
                lastPingTime = System.currentTimeMillis();
                try {
                    JSONObject ping = new JSONObject();
                    ping.put("type", "ping");
                    ping.put("client_time", lastPingTime / 1000.0);
                    client.send(ping.toString());
                    msgsSent++;
                } catch (Exception ignored) {}
                mainHandler.postDelayed(this, 1500);
            }
        }
    };

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);

        // Root dark layout
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setBackgroundColor(Color.parseColor("#080D1A"));
        root.setLayoutParams(new ViewGroup.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT,
                ViewGroup.LayoutParams.MATCH_PARENT));

        // 1. Top Header Bar
        LinearLayout header = new LinearLayout(this);
        header.setOrientation(LinearLayout.VERTICAL);
        header.setPadding(24, 28, 24, 16);
        header.setBackgroundColor(Color.parseColor("#0E1626"));

        TextView title = new TextView(this);
        title.setText("⚡ CLOUDARENA MULTIPLAYER");
        title.setTextColor(Color.parseColor("#00FFCC"));
        title.setTextSize(18f);
        title.setTypeface(Typeface.DEFAULT_BOLD);
        header.addView(title);

        tvStatus = new TextView(this);
        tvStatus.setText("● DISCONNECTED | Enter server URL and Join");
        tvStatus.setTextColor(Color.parseColor("#FF5555"));
        tvStatus.setTextSize(13f);
        tvStatus.setPadding(0, 6, 0, 12);
        header.addView(tvStatus);

        // Controls row 1: Server URL
        LinearLayout row1 = new LinearLayout(this);
        row1.setOrientation(LinearLayout.HORIZONTAL);

        etServerUrl = new EditText(this);
        etServerUrl.setHint("Server: ws://192.168.137.1:8080 or wss://tunnel...");
        etServerUrl.setText("ws://10.27.162.66:8080"); // Current PC Wi-Fi address, user can change
        etServerUrl.setTextColor(Color.WHITE);
        etServerUrl.setHintTextColor(Color.GRAY);
        etServerUrl.setTextSize(13f);
        etServerUrl.setBackgroundColor(Color.parseColor("#152238"));
        etServerUrl.setPadding(16, 12, 16, 12);
        LinearLayout.LayoutParams p1 = new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f);
        row1.addView(etServerUrl, p1);

        header.addView(row1);

        // Controls row 2: Room ID + Nickname + Connect Button
        LinearLayout row2 = new LinearLayout(this);
        row2.setOrientation(LinearLayout.HORIZONTAL);
        row2.setPadding(0, 10, 0, 0);

        etRoomId = new EditText(this);
        etRoomId.setHint("Room ID");
        etRoomId.setText("ARENA1");
        etRoomId.setTextColor(Color.parseColor("#00FFCC"));
        etRoomId.setHintTextColor(Color.GRAY);
        etRoomId.setTextSize(13f);
        etRoomId.setBackgroundColor(Color.parseColor("#152238"));
        etRoomId.setPadding(16, 12, 16, 12);
        LinearLayout.LayoutParams pRoom = new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 0.35f);
        pRoom.setMargins(0, 0, 8, 0);
        row2.addView(etRoomId, pRoom);

        etNickname = new EditText(this);
        etNickname.setHint("Nickname");
        etNickname.setText("Commander");
        etNickname.setTextColor(Color.WHITE);
        etNickname.setHintTextColor(Color.GRAY);
        etNickname.setTextSize(13f);
        etNickname.setBackgroundColor(Color.parseColor("#152238"));
        etNickname.setPadding(16, 12, 16, 12);
        LinearLayout.LayoutParams pNick = new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 0.35f);
        pNick.setMargins(0, 0, 8, 0);
        row2.addView(etNickname, pNick);

        btnConnect = new Button(this);
        btnConnect.setText("CONNECT");
        btnConnect.setBackgroundColor(Color.parseColor("#00FFCC"));
        btnConnect.setTextColor(Color.parseColor("#080D1A"));
        btnConnect.setTypeface(Typeface.DEFAULT_BOLD);
        btnConnect.setTextSize(12f);
        LinearLayout.LayoutParams pBtn = new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 0.3f);
        row2.addView(btnConnect, pBtn);

        header.addView(row2);
        root.addView(header);

        // 2. Interactive Arena View
        arenaView = new ArenaView(this);
        arenaView.setMyPlayerId(myPlayerId);
        arenaView.setInputCallback(this);
        LinearLayout.LayoutParams pArena = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f);
        root.addView(arenaView, pArena);

        setContentView(root);

        // Button Listener
        btnConnect.setOnClickListener(v -> {
            if (isConnected) {
                disconnectServer();
            } else {
                connectServer();
            }
        });
    }

    private void connectServer() {
        String urlStr = etServerUrl.getText().toString().trim();
        String room = etRoomId.getText().toString().trim().toUpperCase();
        if (room.isEmpty()) room = "ARENA1";

        if (!urlStr.startsWith("ws://") && !urlStr.startsWith("wss://")) {
            if (urlStr.startsWith("https://")) {
                urlStr = urlStr.replace("https://", "wss://");
            } else if (urlStr.startsWith("http://")) {
                urlStr = urlStr.replace("http://", "ws://");
            } else {
                urlStr = "ws://" + urlStr;
            }
        }

        // Append endpoint if not present
        if (!urlStr.contains("/ws/game/")) {
            if (urlStr.endsWith("/")) urlStr = urlStr.substring(0, urlStr.length() - 1);
            urlStr += "/ws/game/" + room;
        }

        tvStatus.setText("● CONNECTING to " + urlStr + "...");
        tvStatus.setTextColor(Color.parseColor("#FFCC00"));

        try {
            URI uri = new URI(urlStr);
            client = new WebSocketClient(uri, this);
            client.connect();
        } catch (Exception e) {
            tvStatus.setText("● Invalid Server URL: " + e.getMessage());
            tvStatus.setTextColor(Color.parseColor("#FF5555"));
        }
    }

    private void disconnectServer() {
        isConnected = false;
        mainHandler.removeCallbacks(pingRunnable);
        if (client != null) {
            client.close();
            client = null;
        }
        btnConnect.setText("CONNECT");
        btnConnect.setBackgroundColor(Color.parseColor("#00FFCC"));
        btnConnect.setTextColor(Color.parseColor("#080D1A"));
        tvStatus.setText("● DISCONNECTED");
        tvStatus.setTextColor(Color.parseColor("#FF5555"));
    }

    // WebSocket Listeners
    @Override
    public void onOpen() {
        isConnected = true;
        mainHandler.post(() -> {
            btnConnect.setText("DISCONNECT");
            btnConnect.setBackgroundColor(Color.parseColor("#FF3366"));
            btnConnect.setTextColor(Color.WHITE);
            tvStatus.setText("● CONNECTED | Authoritative Sync Active");
            tvStatus.setTextColor(Color.parseColor("#00FFCC"));

            // Send Join Handshake
            try {
                JSONObject join = new JSONObject();
                join.put("type", "join");
                join.put("player_id", myPlayerId);
                join.put("name", etNickname.getText().toString().trim());
                join.put("is_human", true);
                join.put("client_type", "android");
                client.send(join.toString());
                msgsSent++;
            } catch (Exception ignored) {}

            // Start ping loop
            mainHandler.post(pingRunnable);
        });
    }

    @Override
    public void onMessage(String text) {
        msgsRecv++;
        try {
            JSONObject obj = new JSONObject(text);
            String type = obj.optString("type", "");

            if ("welcome".equals(type)) {
                myPlayerId = obj.optString("player_id", myPlayerId);
                arenaView.setMyPlayerId(myPlayerId);
            } else if ("game_state".equals(type)) {
                GameModel.GameState state = GameModel.GameState.fromJson(obj);
                mainHandler.post(() -> {
                    arenaView.updateState(state);
                    tvStatus.setText("● CONNECTED | Ping: " + pingMs + "ms | Sent: " + msgsSent + " | Recv: " + msgsRecv);
                    tvStatus.setTextColor(Color.parseColor("#00FFCC"));
                });
            } else if ("pong".equals(type)) {
                if (lastPingTime > 0) {
                    pingMs = (int) (System.currentTimeMillis() - lastPingTime);
                }
            }
        } catch (Exception ignored) {}
    }

    @Override
    public void onClose(int code, String reason) {
        mainHandler.post(this::disconnectServer);
    }

    @Override
    public void onError(Exception ex) {
        mainHandler.post(() -> {
            disconnectServer();
            tvStatus.setText("● ERROR: " + ex.getMessage());
            tvStatus.setTextColor(Color.parseColor("#FF5555"));
            Toast.makeText(this, "Connection Error: " + ex.getMessage(), Toast.LENGTH_SHORT).show();
        });
    }

    // InputCallback from ArenaView
    @Override
    public void onMovementInput(float dx, float dy, float angle) {
        if (!isConnected || client == null || !client.isOpen()) return;

        inputSeq++;
        try {
            JSONObject input = new JSONObject();
            input.put("type", "input");
            input.put("dx", dx);
            input.put("dy", dy);
            input.put("angle", angle);
            input.put("seq", inputSeq);
            input.put("client_time", System.currentTimeMillis() / 1000.0);
            client.send(input.toString());
            msgsSent++;
        } catch (Exception ignored) {}
    }

    @Override
    protected void onDestroy() {
        super.onDestroy();
        disconnectServer();
    }
}
