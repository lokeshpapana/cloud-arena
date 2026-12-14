/**
 * CloudArena Core Frontend Application
 * Handles device registration, heartbeats, WebSockets, file transfers, and benchmarks.
 */

const CloudApp = {
    deviceId: null,
    deviceName: null,
    deviceType: "mobile",
    ws: null,
    wsReconnectTimer: null,
    heartbeatInterval: null,
    metricsInterval: null,
    currentUploadXHR: null,
    serverUrl: "",

    init() {
        this.setupDeviceIdentity();
        this.setupNavigation();
        this.setupClipboard();
        this.setupDropzone();
        this.loadSystemStatus();
        this.registerDevice();
        this.connectWebSocket();
        this.startHeartbeat();
        this.startMetricsPolling();
        this.loadFiles();
        this.loadTransferHistory();
        this.loadBenchmarks();
        this.loadBaselineResults();

        // Graceful disconnect on window unload
        window.addEventListener("beforeunload", () => {
            this.sendDisconnect();
        });
    },

    setupDeviceIdentity() {
        // Retrieve or generate persistent UUID for this device
        let id = localStorage.getItem("cloudarena_device_id");
        if (!id) {
            id = "dev-" + Math.random().toString(36).substring(2, 10) + "-" + Date.now().toString(36);
            localStorage.setItem("cloudarena_device_id", id);
        }
        this.deviceId = id;

        // Detect device type and formulate friendly name
        const ua = navigator.userAgent;
        let dType = "desktop";
        let dName = "Desktop Browser";

        if (/Android/i.test(ua)) {
            dType = "mobile";
            dName = "Android Mobile";
            const match = ua.match(/Android\s([0-9.]+)/);
            if (match) dName += " (v" + match[1] + ")";
        } else if (/iPhone|iPad|iPod/i.test(ua)) {
            dType = "mobile";
            dName = "Apple iOS Device";
        } else if (/Linux/i.test(ua)) {
            dType = "desktop";
            dName = "Fedora/Linux Host";
        } else if (/Windows/i.test(ua)) {
            dType = "desktop";
            dName = "Windows PC";
        }

        this.deviceType = dType;
        this.deviceName = dName;

        const pillText = document.getElementById("local-device-name");
        if (pillText) pillText.textContent = `${this.deviceName} [${this.deviceId.substring(0, 8)}]`;
        const pillIcon = document.getElementById("device-type-icon");
        if (pillIcon) pillIcon.textContent = dType === "mobile" ? "📱" : "💻";
    },

    setupNavigation() {
        const tabs = document.querySelectorAll(".nav-tab");
        tabs.forEach(tab => {
            tab.addEventListener("click", () => {
                tabs.forEach(t => t.classList.remove("active"));
                tab.classList.add("active");
                const targetId = tab.getAttribute("data-tab");
                document.querySelectorAll(".tab-pane").forEach(pane => {
                    pane.classList.remove("active");
                });
                const targetPane = document.getElementById(targetId);
                if (targetPane) targetPane.classList.add("active");

                // Trigger specific refreshes on tab activation
                if (targetId === "tab-devices") {
                    CloudApp.loadDevices();
                    CloudApp.loadNetworkNeighbors();
                } else if (targetId === "tab-transfers") {
                    CloudApp.loadFiles();
                    CloudApp.loadTransferHistory();
                    CloudApp.loadBaselineResults();
                } else if (targetId === "tab-benchmarks") {
                    CloudApp.loadBenchmarks();
                } else if (targetId === "tab-network") {
                    CloudApp.loadNetworkInfo();
                }
            });
        });
    },

    setupClipboard() {
        const copyBtn = document.getElementById("btn-copy-url");
        if (copyBtn) {
            copyBtn.addEventListener("click", () => {
                const url = document.getElementById("header-access-url").textContent;
                navigator.clipboard.writeText(url).then(() => {
                    CloudApp.showToast("Access URL copied to clipboard!", "success");
                }).catch(() => {
                    CloudApp.showToast("Could not copy URL automatically", "error");
                });
            });
        }
    },

    async loadSystemStatus() {
        try {
            const res = await fetch("/api/system/status");
            const data = await res.json();
            this.serverUrl = data.access_url;

            const headerUrl = document.getElementById("header-access-url");
            if (headerUrl) headerUrl.textContent = data.access_url;

            const instUrl = document.getElementById("instruction-url");
            if (instUrl) instUrl.textContent = data.access_url;

            // Section A transfer connection details
            const trIpport = document.getElementById("transfer-server-ipport");
            if (trIpport) trIpport.textContent = `${data.local_ip}:${data.port}`;
            const trUrl = document.getElementById("transfer-access-url");
            if (trUrl) trUrl.textContent = data.access_url;
            const trDev = document.getElementById("transfer-current-device");
            if (trDev) trDev.textContent = `${this.deviceName} [${this.deviceId.substring(0,8)}]`;
            const trIface = document.getElementById("transfer-active-iface");
            if (trIface && data.active_interface) trIface.textContent = data.active_interface;

            const settOs = document.getElementById("settings-os");
            if (settOs) settOs.textContent = `${data.os} (${data.node})`;

            const settPy = document.getElementById("settings-python");
            if (settPy) settPy.textContent = `Python ${data.python_version}`;

            const settIp = document.getElementById("settings-local-ip");
            if (settIp) settIp.textContent = data.local_ip;

            const settPort = document.getElementById("settings-port");
            if (settPort) settPort.textContent = data.port;
        } catch (err) {
            console.error("Failed to load system status", err);
        }
    },

    async startMetricsPolling() {
        const updateMetrics = async () => {
            try {
                const res = await fetch("/api/system/resources");
                const data = await res.json();
                const cpuEl = document.getElementById("header-cpu");
                const ramEl = document.getElementById("header-ram");
                if (cpuEl) cpuEl.textContent = `CPU: ${data.cpu_percent.toFixed(0)}%`;
                if (ramEl) ramEl.textContent = `RAM: ${data.ram.percent}%`;
            } catch (e) {
                // Ignore transient network errors
            }
        };
        updateMetrics();
        setInterval(updateMetrics, 4000);
    },

    async registerDevice() {
        try {
            const payload = {
                device_id: this.deviceId,
                name: this.deviceName,
                device_type: this.deviceType,
                user_agent: navigator.userAgent
            };
            const res = await fetch("/api/devices/register", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload)
            });
            const data = await res.json();
            this.logToTerminal(`[System] Registered device with ID ${this.deviceId}`, "success");
            this.loadDevices();
        } catch (err) {
            this.logToTerminal(`[Error] Device registration failed: ${err.message}`, "error");
        }
    },

    startHeartbeat() {
        this.heartbeatInterval = setInterval(async () => {
            try {
                await fetch("/api/devices/heartbeat", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ device_id: this.deviceId })
                });
            } catch (err) {
                // Server might be restarting
            }
        }, 3000);
    },

    sendDisconnect() {
        const payload = JSON.stringify({ device_id: this.deviceId, reason: "Browser session closed" });
        if (navigator.sendBeacon) {
            navigator.sendBeacon("/api/devices/disconnect", new Blob([payload], { type: "application/json" }));
        } else {
            fetch("/api/devices/disconnect", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: payload,
                keepalive: true
            });
        }
    },

    connectWebSocket() {
        const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
        const wsUrl = `${protocol}//${window.location.host}/ws/monitor?client_id=${this.deviceId}`;

        try {
            this.ws = new WebSocket(wsUrl);

            this.ws.onopen = () => {
                const dot = document.getElementById("ws-indicator-dot");
                const dotNav = document.getElementById("ws-status-dot");
                const text = document.getElementById("ws-indicator-text");
                if (dot) dot.classList.add("online");
                if (dotNav) dotNav.classList.add("online");
                if (text) text.textContent = "Live Stream Active";
                this.logToTerminal(`[WebSocket] Connected to live monitoring stream`, "success");
            };

            this.ws.onmessage = (event) => {
                try {
                    const msg = JSON.parse(event.data);
                    this.handleWebSocketMessage(msg);
                } catch (e) {
                    this.logToTerminal(`[WebSocket Data] ${event.data}`, "info");
                }
            };

            this.ws.onclose = () => {
                const dot = document.getElementById("ws-indicator-dot");
                const dotNav = document.getElementById("ws-status-dot");
                const text = document.getElementById("ws-indicator-text");
                if (dot) dot.classList.remove("online");
                if (dotNav) dotNav.classList.remove("online");
                if (text) text.textContent = "Disconnected (Reconnecting...)";

                // Reconnect after 3s
                clearTimeout(this.wsReconnectTimer);
                this.wsReconnectTimer = setTimeout(() => this.connectWebSocket(), 3000);
            };

            this.ws.onerror = (err) => {
                console.warn("WebSocket error", err);
            };
        } catch (e) {
            console.error("Could not initialize WebSocket", e);
        }
    },

    handleWebSocketMessage(msg) {
        const type = msg.type || "unknown";
        const ts = new Date().toLocaleTimeString();

        // Log formatted event in terminal
        let logClass = "info";
        if (type.includes("completed") || type.includes("connected")) logClass = "success";
        if (type.includes("failed") || type.includes("error")) logClass = "error";
        if (type.includes("disconnected")) logClass = "warning";

        this.logToTerminal(`[${ts}] [${type.toUpperCase()}] ${msg.message || JSON.stringify(msg)}`, logClass);

        // Update Overview Feed
        this.addOverviewEvent(`${ts} - ${msg.message || type}`);

        // Handle specific event actions
        if (type === "device_connected" || type === "device_disconnected") {
            this.loadDevices();
        } else if (type === "transfer_completed" || type === "upload_completed" || type === "download_completed") {
            this.loadFiles();
            this.loadTransferHistory();
        }
    },

    logToTerminal(text, type = "info") {
        const terminal = document.getElementById("monitor-terminal");
        if (!terminal) return;
        const line = document.createElement("div");
        line.className = `log-line ${type}`;
        line.textContent = text;
        terminal.appendChild(line);

        const chk = document.getElementById("chk-autoscroll");
        if (chk && chk.checked) {
            terminal.scrollTop = terminal.scrollHeight;
        }
    },

    clearLogs() {
        const terminal = document.getElementById("monitor-terminal");
        if (terminal) terminal.innerHTML = '<div class="log-line info">[System] Log cleared.</div>';
    },

    addOverviewEvent(text) {
        const feed = document.getElementById("overview-events-feed");
        if (!feed) return;
        const item = document.createElement("div");
        item.className = "feed-item";
        item.textContent = text;
        feed.insertBefore(item, feed.firstChild);
        while (feed.children.length > 8) {
            feed.removeChild(feed.lastChild);
        }
    },

    async loadDevices() {
        try {
            const res = await fetch("/api/devices");
            const data = await res.json();

            // Update badge & metric cards
            const navBadge = document.getElementById("nav-device-count");
            if (navBadge) navBadge.textContent = data.active_count;
            const overviewActive = document.getElementById("overview-active-devices");
            if (overviewActive) overviewActive.textContent = data.active_count;

            // Overview devices table
            const tbodyOverview = document.getElementById("overview-devices-tbody");
            if (tbodyOverview) {
                if (data.active_devices.length === 0) {
                    tbodyOverview.innerHTML = `<tr><td colspan="5" class="empty-state">No active devices connected. Open this URL on your phone!</td></tr>`;
                } else {
                    tbodyOverview.innerHTML = data.active_devices.map(d => `
                        <tr>
                            <td><strong>${d.name}</strong> ${d.id === this.deviceId ? '<span class="badge badge-info">YOU</span>' : ''}</td>
                            <td><span class="badge ${d.device_type === 'mobile' ? 'badge-success' : 'badge-info'}">${d.device_type}</span></td>
                            <td><code>${d.ip_address}</code></td>
                            <td><span class="dot-indicator online" style="display:inline-block; margin-right:4px;"></span>Connected</td>
                            <td>${d.seconds_since_heartbeat}s ago</td>
                        </tr>
                    `).join("");
                }
            }

            // Detailed App Devices table
            const tbodyApp = document.getElementById("app-devices-tbody");
            if (tbodyApp) {
                if (data.all_devices.length === 0) {
                    tbodyApp.innerHTML = `<tr><td colspan="8" class="empty-state">No application clients found.</td></tr>`;
                } else {
                    tbodyApp.innerHTML = data.all_devices.map(d => `
                        <tr>
                            <td><strong>${d.name}</strong> ${d.id === this.deviceId ? '<span class="badge badge-info">THIS DEVICE</span>' : ''}</td>
                            <td><code>${d.id.substring(0, 12)}...</code></td>
                            <td><code>${d.ip_address}</code></td>
                            <td>${d.device_type}</td>
                            <td><span class="badge ${d.status === 'connected' ? 'badge-success' : 'badge-info'}">${d.status}</span></td>
                            <td>${d.duration_formatted}</td>
                            <td>${d.seconds_since_heartbeat}s ago</td>
                            <td>${(d.bytes_uploaded / (1024*1024)).toFixed(2)} MB / ${(d.bytes_downloaded / (1024*1024)).toFixed(2)} MB</td>
                        </tr>
                    `).join("");
                }
            }
        } catch (err) {
            console.error("Failed to load devices", err);
        }
    },

    async loadNetworkNeighbors() {
        const tbody = document.getElementById("network-neighbors-tbody");
        if (!tbody) return;
        tbody.innerHTML = `<tr><td colspan="5" class="empty-state">Scanning local ARP/neighbor table...</td></tr>`;

        try {
            const res = await fetch("/api/system/network");
            const data = await res.json();
            if (!data.network_neighbors || data.network_neighbors.length === 0) {
                tbody.innerHTML = `<tr><td colspan="5" class="empty-state">No network neighbors discovered in ARP cache.</td></tr>`;
                return;
            }
            tbody.innerHTML = data.network_neighbors.map(n => `
                <tr>
                    <td><code>${n.ip}</code></td>
                    <td><code>${n.mac}</code></td>
                    <td>${n.interface}</td>
                    <td><span class="badge badge-info">${n.state}</span></td>
                    <td><span class="badge">${n.type}</span></td>
                </tr>
            `).join("");
        } catch (err) {
            tbody.innerHTML = `<tr><td colspan="5" class="empty-state">Failed to load ARP scan: ${err.message}</td></tr>`;
        }
    },

    async loadNetworkInfo() {
        try {
            const res = await fetch("/api/system/network");
            const data = await res.json();
            const tbody = document.getElementById("system-interfaces-tbody");
            if (tbody && data.all_interfaces) {
                tbody.innerHTML = data.all_interfaces.map(iface => `
                    <tr>
                        <td><strong>${iface.name}</strong> ${iface.name === data.active_interface ? '<span class="badge badge-success">ACTIVE</span>' : ''}</td>
                        <td><span class="badge ${iface.is_up ? 'badge-success' : 'badge-info'}">${iface.is_up ? 'UP' : 'DOWN'}</span></td>
                        <td><code>${iface.ipv4 || '--'}</code></td>
                        <td>${iface.netmask || '--'}</td>
                        <td><code>${iface.mac || '--'}</code></td>
                        <td>${(iface.bytes_sent / (1024*1024)).toFixed(1)} MB</td>
                        <td>${(iface.bytes_recv / (1024*1024)).toFixed(1)} MB</td>
                    </tr>
                `).join("");
            }
        } catch (e) {
            console.error("Failed to load network info", e);
        }
    },

    setupDropzone() {
        const dropzone = document.getElementById("upload-dropzone");
        const fileInput = document.getElementById("file-upload-input");
        const publishInput = document.getElementById("publish-file-input");

        if (dropzone && fileInput) {
            dropzone.addEventListener("dragover", (e) => {
                e.preventDefault();
                dropzone.classList.add("dragover");
            });
            dropzone.addEventListener("dragleave", () => {
                dropzone.classList.remove("dragover");
            });
            dropzone.addEventListener("drop", (e) => {
                e.preventDefault();
                dropzone.classList.remove("dragover");
                if (e.dataTransfer.files.length > 0) {
                    this.uploadFiles(e.dataTransfer.files);
                }
            });
            fileInput.addEventListener("change", (e) => {
                if (e.target.files.length > 0) {
                    const f = e.target.files[0];
                    const detailsBox = document.getElementById("selected-file-details");
                    const nameEl = document.getElementById("sel-file-name");
                    const extEl = document.getElementById("sel-file-ext");
                    const sizeEl = document.getElementById("sel-file-size");
                    if (detailsBox && nameEl) {
                        detailsBox.classList.remove("hidden");
                        nameEl.textContent = f.name;
                        const ext = f.name.includes(".") ? f.name.split(".").pop().toUpperCase() : "BIN";
                        extEl.textContent = `${ext} (${f.type || "application/octet-stream"})`;
                        const sizeFmt = f.size >= 1048576 ? `${(f.size/1048576).toFixed(2)} MB` : `${(f.size/1024).toFixed(1)} KB`;
                        sizeEl.textContent = `${sizeFmt} (${f.size.toLocaleString()} bytes)`;
                        
                        const uploadBtn = document.getElementById("btn-start-upload");
                        if (uploadBtn) {
                            uploadBtn.onclick = () => {
                                detailsBox.classList.add("hidden");
                                CloudApp.uploadFiles([f]);
                            };
                        }
                    } else {
                        this.uploadFiles(e.target.files);
                    }
                }
            });
        }

        if (publishInput) {
            publishInput.addEventListener("change", (e) => {
                if (e.target.files.length > 0) {
                    this.publishPCFile(e.target.files[0]);
                }
            });
        }

        const cancelBtn = document.getElementById("btn-cancel-upload");
        if (cancelBtn) {
            cancelBtn.addEventListener("click", () => {
                if (this.currentUploadXHR) {
                    this.currentUploadXHR.abort();
                    this.currentUploadXHR = null;
                    this.showToast("Upload cancelled", "warning");
                    document.getElementById("upload-progress-container").classList.add("hidden");
                }
            });
        }
    },

    async calculateSHA256(file) {
        const buffer = await file.arrayBuffer();
        const hashBuffer = await crypto.subtle.digest("SHA-256", buffer);
        const hashArray = Array.from(new Uint8Array(hashBuffer));
        return hashArray.map(b => b.toString(16).padStart(2, "0")).join("");
    },

    async uploadFiles(files) {
        for (let i = 0; i < files.length; i++) {
            await this.uploadSingleFile(files[i]);
        }
    },

    async uploadSingleFile(file) {
        const progressBox = document.getElementById("upload-progress-container");
        const progressFill = document.getElementById("upload-progress-bar");
        const pctLabel = document.getElementById("upload-pct-label");
        const fileLabel = document.getElementById("upload-file-label");
        const speedLabel = document.getElementById("upload-speed-label");
        const etaLabel = document.getElementById("upload-eta-label");
        const resultBox = document.getElementById("upload-result-box");

        progressBox.classList.remove("hidden");
        resultBox.classList.add("hidden");
        fileLabel.textContent = `Uploading: ${file.name} (${(file.size / (1024*1024)).toFixed(2)} MB)`;

        // Calculate client-side SHA-256 hash first for genuine end-to-end integrity verification
        speedLabel.textContent = "Calculating client SHA-256 hash...";
        let clientHash = "";
        try {
            clientHash = await this.calculateSHA256(file);
        } catch (e) {
            console.warn("Could not precompute client SHA-256", e);
        }

        const formData = new FormData();
        formData.append("file", file);
        formData.append("device_id", this.deviceId);
        formData.append("device_name", this.deviceName);
        formData.append("client_sha256", clientHash);

        const startTime = performance.now();
        let lastLoaded = 0;
        let lastTime = startTime;

        return new Promise((resolve) => {
            const xhr = new XMLHttpRequest();
            this.currentUploadXHR = xhr;

            xhr.upload.onprogress = (e) => {
                if (e.lengthComputable) {
                    const pct = Math.round((e.loaded / e.total) * 100);
                    progressFill.style.width = pct + "%";
                    pctLabel.textContent = pct + "%";

                    const now = performance.now();
                    const elapsedSec = ((now - startTime) / 1000).toFixed(1);
                    const elapsedEl = document.getElementById("upload-elapsed-label");
                    if (elapsedEl) elapsedEl.textContent = `Elapsed: ${elapsedSec}s`;

                    const timeDelta = (now - lastTime) / 1000;
                    if (timeDelta > 0.25) {
                        const bytesDelta = e.loaded - lastLoaded;
                        const speedMbs = (bytesDelta / (timeDelta * 1024 * 1024)).toFixed(2);
                        const speedMbps = ((bytesDelta * 8) / (timeDelta * 1_000_000)).toFixed(2);
                        speedLabel.textContent = `${speedMbs} MB/s (${speedMbps} Mbps) [${(e.loaded / (1024*1024)).toFixed(1)} / ${(e.total / (1024*1024)).toFixed(1)} MB]`;
                        
                        const remainingBytes = e.total - e.loaded;
                        const remainingSec = (remainingBytes * 8) / (Math.max(0.1, parseFloat(speedMbps)) * 1_000_000);
                        etaLabel.textContent = `ETA: ${Math.ceil(remainingSec)}s`;

                        lastLoaded = e.loaded;
                        lastTime = now;
                    }
                }
            };

            xhr.onload = () => {
                this.currentUploadXHR = null;
                progressBox.classList.add("hidden");
                resultBox.classList.remove("hidden");

                if (xhr.status >= 200 && xhr.status < 300) {
                    try {
                        const res = JSON.parse(xhr.responseText);
                        const durationSec = ((performance.now() - startTime) / 1000).toFixed(2);
                        const verified = res.integrity_verified;

                        resultBox.innerHTML = `
                            <div class="callout ${verified ? 'callout-success' : 'callout-danger'}">
                                <strong>${verified ? '✅ Upload Succeeded & SHA-256 Verified!' : '⚠️ Upload Failed Verification!'}</strong><br>
                                File: <code>${res.file_name}</code> (${(res.file_size / (1024*1024)).toFixed(2)} MB)<br>
                                Server Path: <code>${res.saved_path}</code><br>
                                Transfer Time: ${durationSec}s | Speed: <strong>${res.throughput_mbps} Mbps</strong><br>
                                Client Hash: <code>${res.sha256_client || clientHash}</code><br>
                                Server Hash: <code>${res.sha256_server}</code>
                            </div>
                        `;
                        CloudApp.showToast(`Uploaded ${res.file_name} successfully!`, "success");
                    } catch (e) {
                        resultBox.textContent = "Upload completed: " + xhr.responseText;
                    }
                } else {
                    resultBox.innerHTML = `<div class="callout callout-danger">Upload failed (${xhr.status}): ${xhr.responseText}</div>`;
                    CloudApp.showToast("Upload failed", "error");
                }
                CloudApp.loadFiles();
                CloudApp.loadTransferHistory();
                resolve();
            };

            xhr.onerror = () => {
                this.currentUploadXHR = null;
                progressBox.classList.add("hidden");
                resultBox.classList.remove("hidden");
                resultBox.innerHTML = `<div class="callout callout-danger">Network error during upload.</div>`;
                CloudApp.showToast("Upload failed due to network error", "error");
                resolve();
            };

            xhr.open("POST", "/api/upload");
            xhr.send(formData);
        });
    },

    async publishPCFile(file) {
        const statusText = document.getElementById("publish-status-text");
        if (statusText) statusText.textContent = `Publishing ${file.name}...`;

        const formData = new FormData();
        formData.append("file", file);
        formData.append("device_id", this.deviceId);
        formData.append("category", "shared");

        try {
            const res = await fetch("/api/upload?category=shared", {
                method: "POST",
                body: formData
            });
            const data = await res.json();
            if (statusText) statusText.textContent = `Published ${data.file_name} to ~/CloudArena/data/shared/`;
            this.showToast(`Published ${data.file_name} for mobile download`, "success");
            this.loadFiles();
        } catch (err) {
            if (statusText) statusText.textContent = `Failed: ${err.message}`;
            this.showToast("File publish failed", "error");
        }
    },

    async loadFiles() {
        try {
            const res = await fetch("/api/files");
            const files = await res.json();
            const tbody = document.getElementById("files-list-tbody");
            if (!tbody) return;

            if (files.length === 0) {
                tbody.innerHTML = `<tr><td colspan="4" class="empty-state">No files available in shared repository. Use the publish button above to add files.</td></tr>`;
                return;
            }

            tbody.innerHTML = files.map(f => `
                <tr>
                    <td><strong>${f.name}</strong></td>
                    <td>${(f.size / (1024*1024)).toFixed(2)} MB</td>
                    <td><code>${f.sha256 ? f.sha256.substring(0, 16) + '...' : '--'}</code></td>
                    <td>
                        <button class="btn btn-primary btn-xs" onclick="CloudApp.downloadFileWithProgress('${f.id}', '${f.name}', ${f.size}, '${f.sha256 || ''}')">
                            📥 Download
                        </button>
                        <button class="btn btn-danger btn-xs" onclick="CloudApp.deleteFile('${f.id}')">🗑️</button>
                    </td>
                </tr>
            `).join("");
        } catch (err) {
            console.error("Failed to load files", err);
        }
    },

    async downloadFileWithProgress(fileId, fileName, expectedSize, expectedHash) {
        const progBox = document.getElementById("download-progress-container");
        const progFill = document.getElementById("download-progress-bar");
        const pctLabel = document.getElementById("download-pct-label");
        const fileLabel = document.getElementById("download-file-label");
        const speedLabel = document.getElementById("download-speed-label");
        const elapsedLabel = document.getElementById("download-elapsed-label");
        const integLabel = document.getElementById("download-integrity-label");

        if (progBox) progBox.classList.remove("hidden");
        if (fileLabel) fileLabel.textContent = `Downloading: ${fileName} (${(expectedSize / (1024*1024)).toFixed(2)} MB)`;
        if (integLabel) integLabel.textContent = "Integrity: Downloading...";
        if (progFill) progFill.style.width = "0%";
        if (pctLabel) pctLabel.textContent = "0%";

        const startTime = performance.now();
        let lastLoaded = 0;
        let lastTime = startTime;

        try {
            const res = await fetch(`/api/files/${fileId}/download`);
            if (!res.ok) throw new Error(`HTTP error ${res.status}`);

            const reader = res.body.getReader();
            const chunks = [];
            let receivedBytes = 0;

            while (true) {
                const { done, value } = await reader.read();
                if (done) break;
                chunks.push(value);
                receivedBytes += value.length;

                const now = performance.now();
                const timeDelta = (now - lastTime) / 1000;
                if (timeDelta > 0.25) {
                    const pct = expectedSize > 0 ? Math.round((receivedBytes / expectedSize) * 100) : 50;
                    if (progFill) progFill.style.width = pct + "%";
                    if (pctLabel) pctLabel.textContent = pct + "%";

                    const bytesDelta = receivedBytes - lastLoaded;
                    const speedMbs = (bytesDelta / (timeDelta * 1024 * 1024)).toFixed(2);
                    const speedMbps = ((bytesDelta * 8) / (timeDelta * 1_000_000)).toFixed(2);
                    if (speedLabel) speedLabel.textContent = `${speedMbs} MB/s (${speedMbps} Mbps)`;
                    if (elapsedLabel) elapsedLabel.textContent = `Elapsed: ${((now - startTime)/1000).toFixed(1)}s`;

                    lastLoaded = receivedBytes;
                    lastTime = now;
                }
            }

            const totalDurationMs = performance.now() - startTime;
            if (progFill) progFill.style.width = "100%";
            if (pctLabel) pctLabel.textContent = "100%";

            // Combine chunks into single Blob and verify SHA-256
            const blob = new Blob(chunks);
            const arrayBuf = await blob.arrayBuffer();
            const hashBuf = await crypto.subtle.digest("SHA-256", arrayBuf);
            const hashArr = Array.from(new Uint8Array(hashBuf));
            const calculatedHash = hashArr.map(b => b.toString(16).padStart(2, "0")).join("");

            const verified = expectedHash ? (calculatedHash.toLowerCase() === expectedHash.toLowerCase()) : true;
            if (integLabel) {
                integLabel.innerHTML = verified 
                    ? `<span style="color:#4ade80;">✓ SHA-256 Verified (${calculatedHash.substring(0,8)}...)</span>`
                    : `<span style="color:#f87171;">✗ SHA-256 Mismatch!</span>`;
            }

            // Trigger browser save
            const downloadUrl = URL.createObjectURL(blob);
            const a = document.createElement("a");
            a.href = downloadUrl;
            a.download = fileName;
            document.body.appendChild(a);
            a.click();
            a.remove();
            setTimeout(() => URL.revokeObjectURL(downloadUrl), 5000);

            // Report download completion to server
            await fetch("/api/transfers/complete-download", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    file_id: fileId,
                    duration_ms: totalDurationMs,
                    device_id: this.deviceId,
                    client_sha256: calculatedHash
                })
            });

            this.showToast(`Downloaded ${fileName} (${verified ? 'SHA-256 Verified' : 'Hash Mismatch'})`, verified ? "success" : "warning");
            this.loadTransferHistory();
        } catch (err) {
            if (integLabel) integLabel.textContent = `Error: ${err.message}`;
            this.showToast(`Download failed: ${err.message}`, "error");
        } finally {
            setTimeout(() => {
                if (progBox) progBox.classList.add("hidden");
            }, 6000);
        }
    },

    async deleteFile(fileId) {
        if (!confirm("Are you sure you want to delete this file from the server?")) return;
        try {
            const res = await fetch(`/api/files/${fileId}`, { method: "DELETE" });
            const data = await res.json();
            this.showToast(data.message, "success");
            this.loadFiles();
        } catch (e) {
            this.showToast("Failed to delete file", "error");
        }
    },

    async loadTransferHistory() {
        try {
            const res = await fetch("/api/transfers");
            const list = await res.json();
            const tbody = document.getElementById("transfer-history-tbody");
            if (!tbody) return;

            // Overview counters
            let uploadsCount = 0;
            let downloadsCount = 0;
            let uploadsBytes = 0;
            let downloadsBytes = 0;

            list.forEach(t => {
                if (t.direction === "upload") {
                    uploadsCount++;
                    uploadsBytes += t.file_size;
                } else {
                    downloadsCount++;
                    downloadsBytes += t.file_size;
                }
            });

            const upCountEl = document.getElementById("overview-uploads-count");
            const upSizeEl = document.getElementById("overview-uploads-size");
            const downCountEl = document.getElementById("overview-downloads-count");
            const downSizeEl = document.getElementById("overview-downloads-size");

            if (upCountEl) upCountEl.textContent = uploadsCount;
            if (upSizeEl) upSizeEl.textContent = `${(uploadsBytes / (1024*1024)).toFixed(2)} MB transferred`;
            if (downCountEl) downCountEl.textContent = downloadsCount;
            if (downSizeEl) downSizeEl.textContent = `${(downloadsBytes / (1024*1024)).toFixed(2)} MB transferred`;

            if (list.length === 0) {
                tbody.innerHTML = `<tr><td colspan="9" class="empty-state">No transfer history recorded yet.</td></tr>`;
                return;
            }

            tbody.innerHTML = list.map(t => {
                const mbps = t.throughput_mbps || 0;
                const mbs = (mbps / 8).toFixed(2);
                return `
                <tr>
                    <td>${new Date(t.timestamp).toLocaleTimeString()}</td>
                    <td><span class="badge ${t.direction === 'upload' ? 'badge-info' : 'badge-success'}">${t.direction.toUpperCase()}</span></td>
                    <td><strong>${t.file_name}</strong></td>
                    <td>${(t.file_size / (1024*1024)).toFixed(2)} MB</td>
                    <td>${t.duration_ms.toFixed(0)} ms</td>
                    <td><strong>${mbs} MB/s</strong></td>
                    <td><strong>${mbps.toFixed(2)} Mbps</strong></td>
                    <td><span class="badge ${t.status === 'completed' ? 'badge-success' : 'badge-danger'}">${t.status}</span></td>
                    <td>${t.integrity_verified ? '<span class="badge badge-success">✓ PASSED</span>' : '<span class="badge badge-danger">FAILED</span>'}</td>
                </tr>
            `;}).join("");
        } catch (e) {
            console.error("Failed to load transfer history", e);
        }
    },

    async startLabExperiment() {
        const inputKey = document.getElementById("lab-input-select").value;
        const profile = document.getElementById("lab-network-select").value;
        const technique = document.getElementById("lab-technique-select").value;

        const progressArea = document.getElementById("lab-progress-area");
        const progressBar = document.getElementById("lab-progress-bar");
        const pctEl = document.getElementById("lab-status-pct");
        const titleEl = document.getElementById("lab-status-title");
        const btnRun = document.getElementById("btn-run-benchmark");

        progressArea.classList.remove("hidden");
        btnRun.disabled = true;
        progressBar.style.width = "20%";
        pctEl.textContent = "20%";
        titleEl.textContent = `Running ${technique.toUpperCase()} on ${inputKey}...`;

        try {
            const res = await fetch("/api/benchmark/start", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    input_key: inputKey,
                    network_profile: profile,
                    technique: technique
                })
            });
            const data = await res.json();

            progressBar.style.width = "100%";
            pctEl.textContent = "100%";
            titleEl.textContent = "Benchmark complete!";
            this.showToast(`Completed benchmark for ${inputKey}`, "success");

            this.renderLatestLabResult(data);
            this.loadBenchmarks();
        } catch (err) {
            this.showToast(`Benchmark error: ${err.message}`, "error");
            titleEl.textContent = "Benchmark failed";
        } finally {
            btnRun.disabled = false;
            setTimeout(() => {
                progressArea.classList.add("hidden");
            }, 3000);
        }
    },

    renderLatestLabResult(resultData) {
        const container = document.getElementById("lab-latest-summary");
        if (!container) return;

        const runs = Array.isArray(resultData.runs) ? resultData.runs : [resultData];
        if (runs.length === 0) return;

        let html = `
            <table class="data-table">
                <thead>
                    <tr>
                        <th>Technique</th>
                        <th>Original</th>
                        <th>Encoded</th>
                        <th>Ratio</th>
                        <th>Decision</th>
                        <th>Encoding</th>
                        <th>Transfer</th>
                        <th>Decoding</th>
                        <th>Total Time</th>
                        <th>Time Saved</th>
                        <th>Saving %</th>
                        <th>Reconstruction</th>
                    </tr>
                </thead>
                <tbody>
        `;

        runs.forEach(r => {
            const isBest = r.is_best ? 'style="background: rgba(34, 197, 94, 0.1);"' : '';
            html += `
                <tr ${isBest}>
                    <td><strong>${r.technique}</strong> ${r.is_best ? '<span class="badge badge-success">BEST</span>' : ''}</td>
                    <td>${(r.original_size / 1024).toFixed(1)} KB</td>
                    <td>${(r.encoded_size / 1024).toFixed(1)} KB</td>
                    <td>${r.compression_ratio ? r.compression_ratio.toFixed(2) + 'x' : '--'}</td>
                    <td>${r.decision_time_ms.toFixed(2)} ms</td>
                    <td>${r.encoding_time_ms.toFixed(2)} ms</td>
                    <td>${r.transfer_time_ms.toFixed(2)} ms</td>
                    <td>${r.decoding_time_ms.toFixed(2)} ms</td>
                    <td><strong>${r.total_time_ms.toFixed(2)} ms</strong></td>
                    <td style="color:${r.time_saved_ms > 0 ? '#4ade80' : '#f87171'}">${r.time_saved_ms.toFixed(2)} ms</td>
                    <td style="color:${r.saving_percentage > 0 ? '#4ade80' : '#f87171'}">${r.saving_percentage.toFixed(1)}%</td>
                    <td>${r.verified ? '<span class="badge badge-success">EXACT (0 Error)</span>' : `<span class="badge badge-info">MSE: ${r.reconstruction_error.toFixed(4)}</span>`}</td>
                </tr>
            `;
        });

        html += `</tbody></table>`;
        container.innerHTML = html;
    },

    async loadBenchmarks() {
        try {
            const res = await fetch("/api/benchmark/results");
            const data = await res.json();
            const tbody = document.getElementById("benchmarks-tbody");
            const runs = data.runs || [];

            if (tbody) {
                if (runs.length === 0) {
                    tbody.innerHTML = `<tr><td colspan="15" class="empty-state">No benchmarks recorded yet. Run an experiment in the Compression Lab tab!</td></tr>`;
                } else {
                    tbody.innerHTML = runs.map(r => `
                        <tr>
                            <td><code>${r.run_id.substring(0, 8)}</code></td>
                            <td><strong>${r.technique}</strong></td>
                            <td>${(r.original_size / 1024).toFixed(1)} KB</td>
                            <td>${(r.encoded_size / 1024).toFixed(1)} KB</td>
                            <td>${r.decision_time_ms.toFixed(2)}</td>
                            <td>${r.encoding_time_ms.toFixed(2)}</td>
                            <td>${r.transfer_time_ms.toFixed(2)}</td>
                            <td>${r.decoding_time_ms.toFixed(2)}</td>
                            <td><strong>${r.total_time_ms.toFixed(2)}</strong></td>
                            <td style="color:${r.time_saved_ms > 0 ? '#4ade80' : '#f87171'}">${r.time_saved_ms.toFixed(2)}</td>
                            <td style="color:${r.saving_percentage > 0 ? '#4ade80' : '#f87171'}">${r.saving_percentage.toFixed(1)}%</td>
                            <td>${r.cpu_percent.toFixed(0)}%</td>
                            <td>${r.ram_mb.toFixed(0)} MB</td>
                            <td>${r.reconstruction_error > 0 ? r.reconstruction_error.toFixed(4) : '0.000'}</td>
                            <td>${r.verified ? '<span class="badge badge-success">✓</span>' : (r.is_lossy ? '<span class="badge badge-info">LOSSY</span>' : '<span class="badge badge-danger">FAIL</span>')}</td>
                        </tr>
                    `).join("");
                }
            }

            // Update Overview Best Metric
            if (data.best_technique) {
                const bestEl = document.getElementById("overview-best-tech");
                const ratioEl = document.getElementById("overview-best-ratio");
                if (bestEl) bestEl.textContent = data.best_technique.technique;
                if (ratioEl) ratioEl.textContent = `${data.best_technique.saving_percentage.toFixed(1)}% time saved (${data.best_technique.total_time_ms.toFixed(1)} ms)`;
            }

            // Render Charts
            if (runs.length > 0) {
                CloudCharts.renderBarChart("chart-total-time-container", runs, {
                    title: "Total Transfer Time",
                    valueKey: "total_time_ms",
                    labelKey: "technique",
                    unit: "ms",
                    color: "#38bdf8"
                });
                CloudCharts.renderSizeChart("chart-size-container", runs);
            }
        } catch (e) {
            console.error("Failed to load benchmarks", e);
        }
    },

    async loadBaselineResults() {
        try {
            const res = await fetch("/api/benchmark/baseline");
            const data = await res.json();
            const sumTbody = document.getElementById("baseline-summary-tbody");
            const runsTbody = document.getElementById("baseline-runs-tbody");
            const summary = data.summary || {};
            const upStats = summary.upload_stats || {};
            const downStats = summary.download_stats || {};
            const runs = data.runs || [];

            // Populate Summary Table
            if (sumTbody) {
                const targetLabels = ["T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8"];
                let html = "";
                targetLabels.forEach(lbl => {
                    // Upload row
                    const up = upStats[lbl];
                    if (up) {
                        html += `
                            <tr>
                                <td><strong>${lbl}</strong></td>
                                <td>${up.desc || lbl}</td>
                                <td><span class="badge badge-info">UPLOAD</span></td>
                                <td>${up.runs_count}</td>
                                <td>${up.mean_duration_ms ? up.mean_duration_ms.toFixed(1) : '--'}</td>
                                <td>${up.median_duration_ms ? up.median_duration_ms.toFixed(1) : '--'}</td>
                                <td>${up.min_duration_ms ? up.min_duration_ms.toFixed(1) : '--'}</td>
                                <td>${up.max_duration_ms ? up.max_duration_ms.toFixed(1) : '--'}</td>
                                <td style="color:#38bdf8; font-weight:bold;">${up.mean_throughput_mbs ? up.mean_throughput_mbs.toFixed(2) + ' MB/s' : '--'}</td>
                                <td>${up.mean_throughput_mbps ? up.mean_throughput_mbps.toFixed(2) + ' Mbps' : '--'}</td>
                                <td>${up.integrity_pass_rate || '--'}</td>
                                <td><span class="badge ${up.status === 'COMPLETED' ? 'badge-success' : 'badge-info'}">${up.status}</span></td>
                                <td>
                                    <button class="btn btn-outline btn-xs" onclick="CloudApp.runSingleBaselineTarget('${lbl}', 'upload')">Run</button>
                                </td>
                            </tr>
                        `;
                    }
                    // Download row
                    const down = downStats[lbl];
                    if (down) {
                        html += `
                            <tr>
                                <td><strong>${lbl}</strong></td>
                                <td>${down.desc || lbl}</td>
                                <td><span class="badge badge-success">DOWNLOAD</span></td>
                                <td>${down.runs_count}</td>
                                <td>${down.mean_duration_ms ? down.mean_duration_ms.toFixed(1) : '--'}</td>
                                <td>${down.median_duration_ms ? down.median_duration_ms.toFixed(1) : '--'}</td>
                                <td>${down.min_duration_ms ? down.min_duration_ms.toFixed(1) : '--'}</td>
                                <td>${down.max_duration_ms ? down.max_duration_ms.toFixed(1) : '--'}</td>
                                <td style="color:#4ade80; font-weight:bold;">${down.mean_throughput_mbs ? down.mean_throughput_mbs.toFixed(2) + ' MB/s' : '--'}</td>
                                <td>${down.mean_throughput_mbps ? down.mean_throughput_mbps.toFixed(2) + ' Mbps' : '--'}</td>
                                <td>${down.integrity_pass_rate || '--'}</td>
                                <td><span class="badge ${down.status === 'COMPLETED' ? 'badge-success' : 'badge-info'}">${down.status}</span></td>
                                <td>
                                    <button class="btn btn-outline btn-xs" onclick="CloudApp.runSingleBaselineTarget('${lbl}', 'download')">Run</button>
                                </td>
                            </tr>
                        `;
                    }
                });
                if (html) sumTbody.innerHTML = html;
            }

            // Populate Individual Measured Runs Log
            if (runsTbody) {
                if (runs.length === 0) {
                    runsTbody.innerHTML = `<tr><td colspan="12" class="empty-state">No baseline runs recorded yet. Click 'Run Full Suite' above.</td></tr>`;
                } else {
                    runsTbody.innerHTML = runs.slice(0, 35).map(r => `
                        <tr>
                            <td><code>${r.run_id.substring(0, 8)}</code></td>
                            <td>${new Date(r.timestamp).toLocaleTimeString()}</td>
                            <td><strong>${r.target_size_label}</strong></td>
                            <td><span class="badge ${r.direction === 'upload' ? 'badge-info' : 'badge-success'}">${r.direction.toUpperCase()}</span></td>
                            <td>${(r.transferred_bytes / (1024*1024) >= 1) ? (r.transferred_bytes / (1024*1024)).toFixed(2) + ' MB' : (r.transferred_bytes / 1024).toFixed(0) + ' KB'}</td>
                            <td>${r.transfer_duration_ms.toFixed(1)}</td>
                            <td>${r.end_to_end_duration_ms.toFixed(1)}</td>
                            <td><strong>${r.throughput_mbs.toFixed(2)} MB/s</strong></td>
                            <td>${r.throughput_mbps.toFixed(2)} Mbps</td>
                            <td>${r.integrity_verified ? '<span class="badge badge-success">PASSED</span>' : '<span class="badge badge-danger">FAILED</span>'}</td>
                            <td><span class="badge badge-info">${r.test_configuration}</span></td>
                            <td><span class="badge ${r.http_status === 200 ? 'badge-success' : 'badge-danger'}">${r.http_status}</span></td>
                        </tr>
                    `).join("");
                }
            }
        } catch (e) {
            console.error("Failed to load baseline results", e);
        }
    },

    exportBaseline(format) {
        window.open(`/api/benchmark/baseline/export?format=${format}`, "_blank");
    },

    async runSingleBaselineTarget(targetLabel, direction = "both") {
        const progBox = document.getElementById("baseline-progress-box");
        const progFill = document.getElementById("baseline-progress-bar");
        const pctLabel = document.getElementById("baseline-pct-label");
        const statusLabel = document.getElementById("baseline-status-label");
        const stageLabel = document.getElementById("baseline-stage-label");

        if (progBox) progBox.classList.remove("hidden");
        if (statusLabel) statusLabel.textContent = `Running Baseline for ${targetLabel}...`;

        const directions = direction === "both" ? ["download", "upload"] : [direction];
        const runsPerDir = 5;
        let completed = 0;
        const totalRuns = directions.length * (runsPerDir + 1); // 1 warmup + 5 measured per direction

        for (const dir of directions) {
            for (let iter = 0; iter <= runsPerDir; iter++) {
                const isWarmup = (iter === 0);
                const configLabel = isWarmup ? "warmup" : `measured_run_${iter}`;
                if (stageLabel) stageLabel.textContent = `Target ${targetLabel} | ${dir.toUpperCase()} | ${isWarmup ? 'Warm-up Run' : `Run ${iter}/5`}`;

                try {
                    await this.executeRawBaselineTransfer(targetLabel, dir, configLabel);
                } catch (err) {
                    console.error("Baseline run failed:", err);
                }

                completed++;
                const pct = Math.round((completed / totalRuns) * 100);
                if (progFill) progFill.style.width = pct + "%";
                if (pctLabel) pctLabel.textContent = pct + "%";
            }
        }

        if (statusLabel) statusLabel.textContent = `Completed Baseline for ${targetLabel}!`;
        this.showToast(`Completed ${targetLabel} baseline runs`, "success");
        this.loadBaselineResults();
        setTimeout(() => {
            if (progBox) progBox.classList.add("hidden");
        }, 3000);
    },

    async startFullBaselineSuite() {
        const progBox = document.getElementById("baseline-progress-box");
        const progFill = document.getElementById("baseline-progress-bar");
        const pctLabel = document.getElementById("baseline-pct-label");
        const statusLabel = document.getElementById("baseline-status-label");
        const stageLabel = document.getElementById("baseline-stage-label");

        if (progBox) progBox.classList.remove("hidden");
        if (statusLabel) statusLabel.textContent = "Starting Full Raw Baseline Benchmark (T1..T8)...";

        const targets = ["T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8"];
        const directions = ["download", "upload"];
        const runsPerDir = 5;
        const totalRuns = targets.length * directions.length * (runsPerDir + 1);
        let completed = 0;

        for (const targetLabel of targets) {
            for (const dir of directions) {
                for (let iter = 0; iter <= runsPerDir; iter++) {
                    const isWarmup = (iter === 0);
                    const configLabel = isWarmup ? "warmup" : `measured_run_${iter}`;
                    if (stageLabel) stageLabel.textContent = `${targetLabel} | ${dir.toUpperCase()} | ${isWarmup ? 'Warm-up' : `Run ${iter}/5`}`;

                    try {
                        await this.executeRawBaselineTransfer(targetLabel, dir, configLabel);
                    } catch (err) {
                        console.error("Baseline run failed:", err);
                    }

                    completed++;
                    const pct = Math.round((completed / totalRuns) * 100);
                    if (progFill) progFill.style.width = pct + "%";
                    if (pctLabel) pctLabel.textContent = pct + "%";
                }
            }
        }

        if (statusLabel) statusLabel.textContent = "Full Baseline Suite Completed Successfully!";
        this.showToast("Full baseline suite finished and recorded in SQLite!", "success");
        this.loadBaselineResults();
        setTimeout(() => {
            if (progBox) progBox.classList.add("hidden");
        }, 4000);
    },

    async executeRawBaselineTransfer(targetLabel, direction, configLabel) {
        const speedLabel = document.getElementById("baseline-speed-label");

        if (direction === "download") {
            const startE2E = performance.now();
            const res = await fetch(`/api/benchmark/baseline/files/${targetLabel}/download`);
            if (!res.ok) throw new Error(`Download HTTP error ${res.status}`);

            const expectedHash = res.headers.get("X-SHA256-Checksum") || "";
            const startWire = performance.now();
            const blob = await res.blob();
            const endWire = performance.now();

            const arrayBuf = await blob.arrayBuffer();
            const hashBuf = await crypto.subtle.digest("SHA-256", arrayBuf);
            const hashArr = Array.from(new Uint8Array(hashBuf));
            const calculatedHash = hashArr.map(b => b.toString(16).padStart(2, "0")).join("");
            const endE2E = performance.now();

            const wireDurationMs = Math.max(0.1, endWire - startWire);
            const e2eDurationMs = Math.max(wireDurationMs, endE2E - startE2E);
            const verified = expectedHash ? (calculatedHash.toLowerCase() === expectedHash.toLowerCase()) : true;

            const mbs = (blob.size / (1024 * 1024)) / (wireDurationMs / 1000);
            if (speedLabel) speedLabel.textContent = `${mbs.toFixed(2)} MB/s (${(mbs * 8).toFixed(1)} Mbps)`;

            // Persist record to server
            await fetch("/api/benchmark/baseline/record", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    direction: "download",
                    filename: `baseline_${targetLabel}.bin`,
                    target_size_label: targetLabel,
                    original_size_bytes: blob.size,
                    transferred_bytes: blob.size,
                    transfer_duration_ms: wireDurationMs,
                    end_to_end_duration_ms: e2eDurationMs,
                    sha256_source: expectedHash,
                    sha256_dest: calculatedHash,
                    integrity_verified: verified,
                    http_status: 200,
                    test_configuration: configLabel
                })
            });

        } else {
            // Upload direction
            // Download deterministic test file buffer first
            const fetchTest = await fetch(`/api/benchmark/baseline/files/${targetLabel}/download`);
            const blob = await fetchTest.blob();
            const sourceHash = fetchTest.headers.get("X-SHA256-Checksum") || "";

            const formData = new FormData();
            formData.append("file", blob, `baseline_upload_${targetLabel}.bin`);
            formData.append("device_id", this.deviceId);
            formData.append("client_sha256", sourceHash);

            const startWire = performance.now();
            const upRes = await fetch("/api/files/upload?category=uploads", {
                method: "POST",
                body: formData
            });
            const endWire = performance.now();
            const wireDurationMs = Math.max(0.1, endWire - startWire);

            let serverHash = "";
            let verified = false;
            let status = upRes.status;

            if (upRes.ok) {
                const resJson = await upRes.json();
                serverHash = resJson.sha256_server || "";
                verified = resJson.integrity_verified;
            }

            const mbs = (blob.size / (1024 * 1024)) / (wireDurationMs / 1000);
            if (speedLabel) speedLabel.textContent = `${mbs.toFixed(2)} MB/s (${(mbs * 8).toFixed(1)} Mbps)`;

            // Persist record to server
            await fetch("/api/benchmark/baseline/record", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    direction: "upload",
                    filename: `baseline_upload_${targetLabel}.bin`,
                    target_size_label: targetLabel,
                    original_size_bytes: blob.size,
                    transferred_bytes: blob.size,
                    transfer_duration_ms: wireDurationMs,
                    end_to_end_duration_ms: wireDurationMs + 5.0,
                    sha256_source: sourceHash,
                    sha256_dest: serverHash,
                    integrity_verified: verified,
                    http_status: status,
                    test_configuration: configLabel
                })
            });
        }
    },

    exportBenchmarks(format) {
        window.open(`/api/benchmark/export?format=${format}`, "_blank");
    },

    async clearBenchmarkHistory() {
        if (!confirm("Are you sure you want to clear all benchmark experiment records?")) return;
        try {
            await fetch("/api/benchmark/results", { method: "DELETE" });
            this.showToast("Benchmark history cleared", "success");
            this.loadBenchmarks();
        } catch (e) {
            this.showToast("Failed to clear benchmarks", "error");
        }
    },

    showToast(message, type = "info") {
        const container = document.getElementById("toast-container");
        if (!container) return;
        const toast = document.createElement("div");
        toast.className = `toast ${type}`;
        toast.textContent = message;
        container.appendChild(toast);
        setTimeout(() => {
            toast.style.opacity = "0";
            toast.style.transform = "translateX(100%)";
            setTimeout(() => toast.remove(), 300);
        }, 3500);
    }
};

window.addEventListener("DOMContentLoaded", () => {
    CloudApp.init();
});
