/**
 * CloudArena Multiplayer Arena & Real Human Verification Module
 */
const ArenaManager = {
    canvas: null,
    ctx: null,
    ws: null,
    roomId: "ARENA1",
    myPlayerId: "web_" + Math.random().toString(36).substring(2, 8),
    myPilotName: "Web Pilot",
    myColor: "#00FFCC",
    isHost: false,
    isConnected: false,
    
    // State
    gameState: null,
    lastPingTime: 0,
    pingMs: 0,
    msgsSent: 0,
    msgsRecv: 0,
    
    // Movement input
    keysDown: {},
    inputInterval: null,
    pingInterval: null,
    animFrameId: null,

    init() {
        this.canvas = document.getElementById("arena-canvas");
        if (!this.canvas) return;
        this.ctx = this.canvas.getContext("2d");

        this.bindEvents();
        this.setupKeyboard();
        this.updateInviteText();
        this.startRenderLoop();
    },

    bindEvents() {
        const btnJoin = document.getElementById("btn-arena-join");
        const btnCreate = document.getElementById("btn-arena-create");
        const btnLeave = document.getElementById("btn-arena-leave");
        const btnSpawn = document.getElementById("btn-spawn-sim");
        const btnStopSim = document.getElementById("btn-stop-sim");
        const btnCopyInvite = document.getElementById("btn-copy-invite");

        if (btnJoin) btnJoin.addEventListener("click", () => this.joinRoom());
        if (btnCreate) btnCreate.addEventListener("click", () => this.createRoom());
        if (btnLeave) btnLeave.addEventListener("click", () => this.leaveRoom());
        if (btnSpawn) btnSpawn.addEventListener("click", () => this.spawnBots(8));
        if (btnStopSim) btnStopSim.addEventListener("click", () => this.stopBots());
        if (btnCopyInvite) {
            btnCopyInvite.addEventListener("click", () => {
                const inviteBox = document.getElementById("arena-invite-text");
                if (inviteBox) {
                    navigator.clipboard.writeText(inviteBox.value).then(() => {
                        if (window.CloudApp) CloudApp.showToast("Room invitation copied to clipboard!", "success");
                    });
                }
            });
        }

        // Tab change listener to auto-resize and generate invite
        document.querySelectorAll(".nav-tab").forEach(tab => {
            tab.addEventListener("click", () => {
                if (tab.getAttribute("data-tab") === "tab-arena") {
                    this.updateInviteText();
                }
            });
        });
    },

    updateInviteText() {
        const inviteBox = document.getElementById("arena-invite-text");
        if (!inviteBox) return;

        const currentHost = window.location.host;
        const currentProto = window.location.protocol;
        const webUrl = `${currentProto}//${currentHost}`;
        const apkUrl = `${webUrl}/static/apk/CloudArena-v1.0.0-debug.apk`;
        const wsProto = currentProto === "https:" ? "wss:" : "ws:";
        const wsServer = `${wsProto}//${currentHost}`;

        inviteBox.value = `🎮 CLOUDARENA MULTIPLAYER INVITATION 🎮\n` +
            `Room Code: ${this.roomId}\n` +
            `1. Install Android APK: ${apkUrl}\n` +
            `2. Server Address: ${wsServer}\n` +
            `3. Open APK, enter Room "${this.roomId}", and tap CONNECT!\n` +
            `(Or play directly in browser: ${webUrl})`;
    },

    createRoom() {
        const newCode = "ARENA" + Math.floor(10 + Math.random() * 90);
        const roomInput = document.getElementById("arena-input-room");
        if (roomInput) roomInput.value = newCode;
        this.roomId = newCode;
        this.joinRoom();
    },

    joinRoom() {
        const roomInput = document.getElementById("arena-input-room");
        const nameInput = document.getElementById("arena-input-name");

        if (roomInput && roomInput.value.trim()) {
            this.roomId = roomInput.value.trim().toUpperCase();
        }
        if (nameInput && nameInput.value.trim()) {
            this.myPilotName = nameInput.value.trim();
        }

        this.updateInviteText();
        this.connectWebSocket();
    },

    leaveRoom() {
        this.disconnectWebSocket();
    },

    connectWebSocket() {
        this.disconnectWebSocket();

        const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
        const wsUrl = `${protocol}//${window.location.host}/ws/game/${this.roomId}`;

        const pill = document.getElementById("arena-status-pill");
        if (pill) {
            pill.textContent = "Connecting...";
            pill.style.background = "#FFCC00";
            pill.style.color = "#080D1A";
        }

        try {
            this.ws = new WebSocket(wsUrl);

            this.ws.onopen = () => {
                this.isConnected = true;
                if (pill) {
                    pill.textContent = `Online (${this.roomId})`;
                    pill.style.background = "#00FFCC";
                    pill.style.color = "#080D1A";
                }

                const btnJoin = document.getElementById("btn-arena-join");
                const btnLeave = document.getElementById("btn-arena-leave");
                if (btnJoin) btnJoin.style.display = "none";
                if (btnLeave) btnLeave.style.display = "inline-block";

                // Send Join Handshake
                this.ws.send(JSON.stringify({
                    type: "join",
                    player_id: this.myPlayerId,
                    name: this.myPilotName,
                    is_human: true,
                    client_type: "browser"
                }));
                this.msgsSent++;

                // Start input and ping loops
                this.startInputLoop();
                this.startPingLoop();
                if (window.CloudApp) CloudApp.showToast(`Joined Room ${this.roomId}`, "success");
            };

            this.ws.onmessage = (event) => {
                this.msgsRecv++;
                try {
                    const msg = JSON.parse(event.data);
                    this.handleMessage(msg);
                } catch (e) {
                    console.error("Game parse error:", e);
                }
            };

            this.ws.onclose = () => {
                this.handleDisconnect();
            };

            this.ws.onerror = (err) => {
                console.error("Game WebSocket error:", err);
                this.handleDisconnect();
            };

        } catch (err) {
            this.handleDisconnect();
        }
    },

    disconnectWebSocket() {
        this.isConnected = false;
        clearInterval(this.inputInterval);
        clearInterval(this.pingInterval);

        if (this.ws) {
            try { this.ws.close(); } catch (e) {}
            this.ws = null;
        }

        const pill = document.getElementById("arena-status-pill");
        if (pill) {
            pill.textContent = "Offline";
            pill.style.background = "#FF5555";
            pill.style.color = "#FFFFFF";
        }

        const btnJoin = document.getElementById("btn-arena-join");
        const btnLeave = document.getElementById("btn-arena-leave");
        if (btnJoin) btnJoin.style.display = "inline-block";
        if (btnLeave) btnLeave.style.display = "none";
    },

    handleDisconnect() {
        this.isConnected = false;
        clearInterval(this.inputInterval);
        clearInterval(this.pingInterval);

        const pill = document.getElementById("arena-status-pill");
        if (pill) {
            pill.textContent = "Disconnected";
            pill.style.background = "#FF5555";
            pill.style.color = "#FFFFFF";
        }

        const btnJoin = document.getElementById("btn-arena-join");
        const btnLeave = document.getElementById("btn-arena-leave");
        if (btnJoin) btnJoin.style.display = "inline-block";
        if (btnLeave) btnLeave.style.display = "none";
    },

    handleMessage(msg) {
        if (msg.type === "welcome") {
            this.myPlayerId = msg.player_id;
            this.myColor = msg.color;
            this.isHost = msg.is_host;
        } else if (msg.type === "game_state") {
            this.gameState = msg;
            this.updatePlayerTables(msg);
        } else if (msg.type === "pong") {
            if (this.lastPingTime > 0) {
                this.pingMs = Math.round((performance.now() - this.lastPingTime));
                const pingDisplay = document.getElementById("arena-ping-display");
                if (pingDisplay) pingDisplay.textContent = `Ping: ${this.pingMs} ms`;
            }
        }
    },

    updatePlayerTables(state) {
        if (!state || !state.players) return;

        const humanTable = document.getElementById("table-human-players");
        const simTable = document.getElementById("table-sim-players");
        const humanCountEl = document.getElementById("human-players-count");
        const simCountEl = document.getElementById("sim-players-count");
        const navCountEl = document.getElementById("nav-arena-player-count");

        let humansHtml = "";
        let simsHtml = "";
        let humansCount = 0;
        let simsCount = 0;

        state.players.forEach(p => {
            if (!p.connected) return;

            const isMe = p.player_id === this.myPlayerId;
            const roleBadge = p.is_host ?
                `<span class="badge" style="background:#FFD700; color:#080D1A; font-weight:bold;">👑 HOST</span>` :
                `<span class="badge" style="background:#1E293B; color:#CAD5E2;">PILOT</span>`;

            if (p.is_human) {
                humansCount++;
                humansHtml += `
                    <tr style="${isMe ? 'background: rgba(0,255,204,0.08); font-weight: bold;' : ''}">
                        <td>${roleBadge}</td>
                        <td>
                            <span style="display:inline-block; width:10px; height:10px; border-radius:50%; background:${p.color}; margin-right:6px;"></span>
                            ${p.name} ${isMe ? '<span style="color:#00FFCC;">(YOU)</span>' : ''}
                        </td>
                        <td><span class="badge" style="background:#0F172A; border:1px solid #334155;">${p.client_type.toUpperCase()}</span></td>
                        <td><span style="color:${p.latency_ms < 50 ? '#00FFCC' : '#FFCC00'}">${p.latency_ms || this.pingMs || '--'} ms</span></td>
                        <td>(${Math.round(p.x)}, ${Math.round(p.y)})</td>
                        <td><span class="badge badge-success">● Active</span></td>
                    </tr>
                `;
            } else {
                simsCount++;
                simsHtml += `
                    <tr>
                        <td><code>${p.player_id}</code></td>
                        <td>
                            <span style="display:inline-block; width:10px; height:10px; border-radius:50%; background:${p.color}; margin-right:6px;"></span>
                            ${p.name}
                        </td>
                        <td>${Math.round(Math.hypot(p.vx, p.vy))} px/s</td>
                        <td>(${Math.round(p.x)}, ${Math.round(p.y)})</td>
                        <td><span class="badge badge-info">● Simulating</span></td>
                    </tr>
                `;
            }
        });

        if (humanTable) {
            humanTable.innerHTML = humansHtml || `<tr><td colspan="6" style="text-align:center; color:#88A0C0;">No human players connected</td></tr>`;
        }
        if (simTable) {
            simTable.innerHTML = simsHtml || `<tr><td colspan="5" style="text-align:center; color:#88A0C0;">No simulated clients running</td></tr>`;
        }
        if (humanCountEl) humanCountEl.textContent = humansCount;
        if (simCountEl) simCountEl.textContent = simsCount;
        if (navCountEl) navCountEl.textContent = humansCount + simsCount;
    },

    setupKeyboard() {
        window.addEventListener("keydown", (e) => {
            const key = e.key.toLowerCase();
            if (["w", "a", "s", "d", "arrowup", "arrowdown", "arrowleft", "arrowright"].includes(key)) {
                this.keysDown[key] = true;
                // Prevent scrolling if on arena canvas
                if (document.activeElement.tagName !== "INPUT" && document.activeElement.tagName !== "TEXTAREA") {
                    e.preventDefault();
                }
            }
        });

        window.addEventListener("keyup", (e) => {
            const key = e.key.toLowerCase();
            if (["w", "a", "s", "d", "arrowup", "arrowdown", "arrowleft", "arrowright"].includes(key)) {
                delete this.keysDown[key];
            }
        });
    },

    startInputLoop() {
        let seq = 0;
        this.inputInterval = setInterval(() => {
            if (!this.isConnected || !this.ws || this.ws.readyState !== WebSocket.OPEN) return;

            let dx = 0;
            let dy = 0;

            if (this.keysDown["w"] || this.keysDown["arrowup"]) dy -= 1;
            if (this.keysDown["s"] || this.keysDown["arrowdown"]) dy += 1;
            if (this.keysDown["a"] || this.keysDown["arrowleft"]) dx -= 1;
            if (this.keysDown["d"] || this.keysDown["arrowright"]) dx += 1;

            let angle = 0;
            if (dx !== 0 || dy !== 0) {
                const mag = Math.hypot(dx, dy);
                dx /= mag;
                dy /= mag;
                angle = (Math.atan2(dy, dx) * 180 / Math.PI + 90) % 360;
                if (angle < 0) angle += 360;
            }

            seq++;
            this.ws.send(JSON.stringify({
                type: "input",
                dx: dx,
                dy: dy,
                angle: angle,
                seq: seq,
                client_time: Date.now() / 1000
            }));
            this.msgsSent++;
        }, 50); // 20 Hz
    },

    startPingLoop() {
        this.pingInterval = setInterval(() => {
            if (!this.isConnected || !this.ws || this.ws.readyState !== WebSocket.OPEN) return;
            this.lastPingTime = performance.now();
            this.ws.send(JSON.stringify({
                type: "ping",
                client_time: Date.now() / 1000
            }));
            this.msgsSent++;
        }, 1500);
    },

    async spawnBots(count = 8) {
        try {
            const res = await fetch(`/api/game/rooms/${this.roomId}/simulate`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ count: count, prefix: "BotTank" })
            });
            const data = await res.json();
            if (window.CloudApp) CloudApp.showToast(`Spawned ${count} simulated bots in ${this.roomId}`, "success");
        } catch (e) {
            if (window.CloudApp) CloudApp.showToast("Failed to spawn bots: " + e.message, "error");
        }
    },

    async stopBots() {
        try {
            await fetch(`/api/game/rooms/${this.roomId}/simulate`, { method: "DELETE" });
            if (window.CloudApp) CloudApp.showToast("Simulated clients cleared", "info");
        } catch (e) {
            if (window.CloudApp) CloudApp.showToast("Failed to stop bots: " + e.message, "error");
        }
    },

    startRenderLoop() {
        const render = () => {
            this.drawArena();
            this.animFrameId = requestAnimationFrame(render);
        };
        this.animFrameId = requestAnimationFrame(render);
    },

    drawArena() {
        if (!this.canvas || !this.ctx) return;
        const ctx = this.ctx;
        const w = this.canvas.width;
        const h = this.canvas.height;

        // Clear Background
        ctx.fillStyle = "#080D1A";
        ctx.fillRect(0, 0, w, h);

        // Draw Grid
        ctx.strokeStyle = "#152238";
        ctx.lineWidth = 1;
        for (let x = 0; x <= w; x += 50) {
            ctx.beginPath();
            ctx.moveTo(x, 0);
            ctx.lineTo(x, h);
            ctx.stroke();
        }
        for (let y = 0; y <= h; y += 50) {
            ctx.beginPath();
            ctx.moveTo(0, y);
            ctx.lineTo(w, y);
            ctx.stroke();
        }

        // Draw Boundary
        ctx.strokeStyle = "#00FFCC";
        ctx.lineWidth = 3;
        ctx.strokeRect(2, 2, w - 4, h - 4);

        if (!this.gameState || !this.gameState.players) {
            ctx.fillStyle = "#88A0C0";
            ctx.font = "16px sans-serif";
            ctx.textAlign = "center";
            ctx.fillText("Join a room to enter the battle arena", w / 2, h / 2);
            return;
        }

        // Draw Tanks
        const tankRadius = 18;
        this.gameState.players.forEach(p => {
            if (!p.connected) return;

            const isMe = p.player_id === this.myPlayerId;

            ctx.save();
            ctx.translate(p.x, p.y);

            // Halo for local player
            if (isMe) {
                ctx.strokeStyle = "rgba(0, 255, 204, 0.5)";
                ctx.lineWidth = 2;
                ctx.beginPath();
                ctx.arc(0, 0, tankRadius + 8, 0, Math.PI * 2);
                ctx.stroke();
            }

            // Rotate
            ctx.rotate((p.angle * Math.PI) / 180);

            // Left Tread
            ctx.fillStyle = "#1E293B";
            ctx.fillRect(-tankRadius - 4, -tankRadius - 2, 8, tankRadius * 2 + 4);
            // Right Tread
            ctx.fillRect(tankRadius - 4, -tankRadius - 2, 8, tankRadius * 2 + 4);

            // Body Hull
            ctx.fillStyle = p.color || "#00FFCC";
            ctx.beginPath();
            ctx.roundRect(-tankRadius, -tankRadius, tankRadius * 2, tankRadius * 2, 6);
            ctx.fill();

            // Gun Barrel
            ctx.strokeStyle = "#FFFFFF";
            ctx.lineWidth = 5;
            ctx.lineCap = "round";
            ctx.beginPath();
            ctx.moveTo(0, 0);
            ctx.lineTo(0, -tankRadius - 12);
            ctx.stroke();

            // Turret Center
            ctx.fillStyle = "#0F172A";
            ctx.beginPath();
            ctx.arc(0, 0, 7, 0, Math.PI * 2);
            ctx.fill();

            ctx.restore(); // Undo rotation

            // Draw Call-Sign & Host Star above tank
            ctx.fillStyle = "#FFFFFF";
            ctx.font = isMe ? "bold 13px sans-serif" : "12px sans-serif";
            ctx.textAlign = "center";
            const tag = (p.is_host ? "👑 " : "") + p.name + (isMe ? " (YOU)" : "");
            ctx.fillText(tag, p.x, p.y - tankRadius - 12);
        });
    }
};

window.addEventListener("DOMContentLoaded", () => {
    ArenaManager.init();
});
