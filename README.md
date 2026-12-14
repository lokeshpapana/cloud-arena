# 🎮 CloudArena - Multiplayer Shooter with Adaptive Compression

[![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)](https://www.docker.com/)
[![Firebase](https://img.shields.io/badge/Firebase-Integrated-orange.svg)](https://firebase.google.com/)
[![Python](https://img.shields.io/badge/Python-3.11-green.svg)](https://www.python.org/)
[![Godot](https://img.shields.io/badge/Godot-4.7-blue.svg)](https://godotengine.org/)

**CloudArena** is a research-focused multiplayer shooter game with real-time adaptive compression for optimizing network performance. Built with Firebase for global matchmaking, Docker for scalable deployment, and advanced compression algorithms (Delta + Zstandard, LZ4, TurboQuant).

---

## 🌟 Key Features

### 🎯 Gameplay
- **8-player multiplayer** shooter with real-time state synchronization
- **Global matchmaking** via Firebase room system
- **Mobile + Desktop** clients (Flutter & Godot)
- **Per-player statistics** (FPS, CPU usage, kills, deaths)

### 🚀 Technology Stack
- **Backend:** Python FastAPI + Firebase Realtime Database
- **Game Engine:** Godot 4.7 (headless server mode)
- **Compression:** Delta encoding + Zstandard/LZ4/TurboQuant
- **Deployment:** Docker Compose (3 containers)
- **Mobile:** Flutter (Android/iOS) with SQLite caching

### 📊 Research Features
- **Socket timing measurement** (actual send/receive microseconds)
- **Compression benchmarking** (720+ controlled experiments)
- **Adaptive engine** (auto-selects best compression per network condition)
- **Real-time metrics** dashboard with Chart.js

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                   Firebase Realtime DB                  │
│         (Rooms, Matches, Leaderboards, Stats)           │
└─────────────────────────────────────────────────────────┘
                            ▲
                            │
┌───────────────────────────┼───────────────────────────┐
│                           │                           │
│  ┌────────────────────────▼────────────────────────┐  │
│  │         Monitor API (FastAPI)                   │  │
│  │  • Room management with health checks           │  │
│  │  • Per-player stats aggregation                 │  │
│  │  • Socket timing logger                         │  │
│  │  • SQLite local storage                         │  │
│  └─────────────────────────────────────────────────┘  │
│                                                        │
│  ┌─────────────────────────────────────────────────┐  │
│  │      Game Server (Godot 4.7 Headless)           │  │
│  │  • 8-player shooter game logic                  │  │
│  │  • Network state compression                    │  │
│  │  • TCP/UDP communication (ports 7777, 47777)    │  │
│  └─────────────────────────────────────────────────┘  │
│                                                        │
│  ┌─────────────────────────────────────────────────┐  │
│  │    Compression API (CloudArena Lab)             │  │
│  │  • Delta + Zstandard / LZ4 / TurboQuant         │  │
│  │  • Benchmark engine (controlled experiments)    │  │
│  │  • Compression ratio analysis                   │  │
│  └─────────────────────────────────────────────────┘  │
│                                                        │
│               Docker Compose Network                   │
└────────────────────────────────────────────────────────┘
                            ▲
                            │
                   ┌────────┴────────┐
                   │                 │
            Flutter Mobile      Desktop Client
            (Android/iOS)       (Godot Native)
```

---

## 🚀 Quick Start

### Prerequisites
- **Docker Desktop** (Windows/Mac/Linux)
- **Firebase Project** (Free Spark plan)
- **Git** (for cloning)

### 1. Clone Repository
```bash
git clone https://github.com/YOUR_USERNAME/CloudArena.git
cd CloudArena
```

### 2. Firebase Setup (5 minutes)
1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Create project or use existing: `cloudarena-16ac5`
3. Enable **Realtime Database** (us-central1, Test Mode)
4. Download **Service Account Key**:
   - Settings → Service Accounts → Generate New Private Key
   - Save as: `firebase-service-account.json` (project root)

### 3. Configure Environment
```bash
cp .env.example .env
# Edit .env and add your FIREBASE_API_KEY
```

### 4. Deploy with Docker
```bash
# Windows
.\deploy.bat

# Linux/Mac
docker-compose build
docker-compose up -d
```

### 5. Verify Deployment
```bash
curl http://localhost:8901/health
# Expected: {"status": "ok", "firebase": "connected"}
```

---

## 🎮 Usage

### Create a Room
```bash
curl -X POST http://localhost:8901/api/rooms/create \
  -H "Content-Type: application/json" \
  -d '{"host_uid":"player1","display_name":"Alice"}'
```

### Join Room
```bash
curl -X POST http://localhost:8901/api/rooms/{ROOM_ID}/join \
  -H "Content-Type: application/json" \
  -d '{"player_uid":"player2","display_name":"Bob"}'
```

### Set Ready & Start Match
```bash
# All players must set ready=true
curl -X POST http://localhost:8901/api/rooms/{ROOM_ID}/ready \
  -H "Content-Type: application/json" \
  -d '{"player_uid":"player1","ready":true}'

# Host starts match when ready_count == total_players
curl -X POST http://localhost:8901/api/rooms/{ROOM_ID}/start \
  -H "Content-Type: application/json" \
  -d '{"host_uid":"player1"}'
```

---

## 📊 Compression Research

### Run Controlled Experiments
```bash
python run_comprehensive_experiments.py \
  --techniques delta_zstandard,lz4,turboquant \
  --trials 5 \
  --mutation-rates 0.0,0.1,0.2,0.5
```

### Results
- **Delta + Zstandard:** 13.12× compression ratio (best)
- **LZ4:** 8.5× compression ratio (fastest)
- **TurboQuant:** 6.2× compression ratio (low latency)

See `CLOUDARENA_RESEARCH_AUDIT_REPORT.md` for full analysis.

---

## 📱 Mobile App

### Android Setup
1. Download `google-services.json` from Firebase Console
2. Place in: `mobile_client/android/app/`
3. Build:
   ```bash
   cd mobile_client
   flutter build apk
   ```

### iOS Setup
1. Download `GoogleService-Info.plist`
2. Place in: `mobile_client/ios/Runner/`
3. Build:
   ```bash
   flutter build ios
   ```

---

## 🔧 Configuration

### Environment Variables (.env)
```env
FIREBASE_PROJECT_ID=cloudarena-16ac5
FIREBASE_API_KEY=AIza...your_key_here
COMPRESSION_MODE=delta_zstandard
MAX_PLAYERS=8
GAME_SERVER_PORT=7777
MONITOR_PORT=8901
COMPRESSION_PORT=8080
```

### Docker Ports
- **7777/tcp:** Game server (player connections)
- **47777/udp:** Game server discovery
- **8901/tcp:** Monitor API (room management, stats)
- **8080/tcp:** Compression API (benchmarks)

---

## 📂 Project Structure

```
CloudArena/
├── app/                          # Compression API (FastAPI)
│   ├── compression/              # Compression algorithms
│   │   ├── delta.py              # Delta encoding
│   │   ├── lz4_codec.py          # LZ4 compression
│   │   ├── turboquant.py         # TurboQuant (custom)
│   │   └── zstandard_codec.py    # Zstandard
│   ├── services/                 # Business logic
│   │   ├── adaptive_engine.py    # Auto-select compression
│   │   ├── benchmark_engine.py   # Controlled experiments
│   │   └── compression_laboratory.py
│   └── main.py                   # FastAPI app
│
├── project/thin_client/thin_client/
│   ├── godot/                    # Godot 4.7 game client
│   │   └── scripts/
│   │       └── networking/
│   │           ├── NetworkTimingLogger.gd  # Socket timing
│   │           └── NetworkState.gd         # State sync
│   └── monitor/                  # Monitor API (FastAPI)
│       ├── server.py             # Main API server
│       ├── firebase_sync.py      # Firebase integration
│       └── Dockerfile.monitor
│
├── mobile_client/                # Flutter mobile app
│   ├── lib/
│   │   ├── screens/
│   │   │   ├── room_screen.dart           # Waiting room UI
│   │   │   └── post_match_stats_screen.dart  # Stats display
│   │   └── database/
│   │       ├── firebase_sync_client.dart  # Firebase client
│   │       └── local_cache_schema.sql     # SQLite schema
│   └── android/
│       └── app/google-services.json  # (not in repo)
│
├── android/                      # Native Android APK builder
│   ├── src/com/cloudarena/tank/
│   │   ├── MainActivity.java
│   │   ├── GameModel.java
│   │   └── WebSocketClient.java
│   └── build_apk.py
│
├── docker-compose.yml            # 3-container orchestration
├── firebase_sync.py              # Firebase sync module
├── .env.example                  # Environment template
├── deploy.bat                    # Windows deployment
├── QUICK_DEPLOY.md               # Quick start guide
└── FIREBASE_SETUP_GUIDE.md       # Detailed Firebase setup
```

---

## 🧪 Testing

### Unit Tests
```bash
pytest tests/ -v
```

### Integration Tests
```bash
# Start services
docker-compose up -d

# Run tests
python -m pytest tests/integration/ -v

# Check logs
docker-compose logs -f
```

### Load Testing
```bash
# Simulate 100 concurrent players
python load_test.py --players 100 --duration 300
```

---

## 🌐 Deployment

### Local Development
```bash
docker-compose up
```

### Cloud Deployment

#### Oracle Cloud (FREE)
- 2 VMs (Always Free Tier)
- 1/8 OCPU, 1 GB RAM each
- See: `FIREBASE_SETUP_GUIDE.md`

#### DigitalOcean ($5/month)
```bash
# Create droplet with Docker pre-installed
# SSH and clone repo
git clone https://github.com/YOUR_USERNAME/CloudArena.git
cd CloudArena
docker-compose up -d
```

#### Google Cloud Run (Serverless)
```bash
gcloud run deploy cloudarena-monitor \
  --source . \
  --platform managed \
  --region us-central1
```

---

## 📊 Performance Metrics

### Compression Ratios (100KB game state)
| Technique         | Ratio  | Compress (μs) | Decompress (μs) |
|-------------------|--------|---------------|-----------------|
| Delta + Zstandard | 13.12× | 1,250         | 850             |
| Delta + LZ4       | 8.5×   | 450           | 320             |
| TurboQuant        | 6.2×   | 180           | 150             |

### Socket Timing (avg per packet)
- **Send:** 1.2 ms
- **Receive:** 0.8 ms
- **Total RTT:** 2.0 ms (local)

### Firebase Free Tier Limits
- **Connections:** 100 simultaneous
- **Storage:** 1 GB
- **Bandwidth:** 10 GB/month
- **Cost:** $0 (Spark plan)

---

## 🤝 Contributing

1. Fork the repository
2. Create feature branch: `git checkout -b feature/amazing-feature`
3. Commit changes: `git commit -m 'Add amazing feature'`
4. Push to branch: `git push origin feature/amazing-feature`
5. Open Pull Request

---

## 📄 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file.

---

## 🙏 Acknowledgments

- **Godot Engine** - Open-source game engine
- **Firebase** - Real-time database and auth
- **FastAPI** - Modern Python web framework
- **Zstandard** - High-performance compression
- **Flutter** - Cross-platform mobile framework

---

## 📞 Support

- **Issues:** [GitHub Issues](https://github.com/YOUR_USERNAME/CloudArena/issues)
- **Docs:** See `QUICK_DEPLOY.md` and `FIREBASE_SETUP_GUIDE.md`
- **Email:** your.email@example.com

---

## 🔐 Security

**⚠️ NEVER commit these files:**
- `firebase-service-account.json` (service account key)
- `.env` (environment variables)
- `google-services.json` (Android Firebase config)

These are in `.gitignore` for safety.

---

**Made with ❤️ for research and gaming**
