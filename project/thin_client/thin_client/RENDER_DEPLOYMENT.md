# Cloud Arena - Render.com Deployment Guide

## Overview

This guide walks through deploying Cloud Arena multiplayer infrastructure to Render.com's free tier.

**Architecture:**
- Proxy server (Python) on Render.com as Web Service
- Godot dedicated server executable on Render.com
- Game clients connect through proxy on public URL
- Room registry in-memory on server

---

## Prerequisites

- [ ] Render.com account (free tier)
- [ ] GitHub repository (fork or push this code)
- [ ] GitHub personal access token (for Render to access repo)

---

## Step 1: Create GitHub Repository

```bash
# Initialize git (if not done)
git init

# Add remote
git remote add origin https://github.com/YOUR_USERNAME/cloud-arena.git

# Commit all files
git add .
git commit -m "Cloud Arena multiplayer - ready for Render deployment"

# Push to GitHub
git branch -M main
git push -u origin main
```

---

## Step 2: Create Render.com Account

1. Go to https://render.com
2. Sign up with GitHub account (easier for auth)
3. Create free tier account
4. Verify email

---

## Step 3: Deploy Proxy Server on Render

### 3a. Create New Web Service

1. Go to Render dashboard
2. Click "New" → "Web Service"
3. Connect your GitHub repository
4. Configure service:

| Setting | Value |
|---------|-------|
| **Name** | `cloud-arena-proxy` |
| **Repository** | `YOUR_USERNAME/cloud-arena` |
| **Branch** | `main` |
| **Build Command** | `echo "No build needed"` |
| **Start Command** | `python proxy_server.py` |
| **Environment** | Python 3 |
| **Region** | (closest to you) |
| **Plan** | Free |

### 3b. Set Environment Variables

In Render dashboard, add environment variables:

```
PORT=10000
GODOT_PORT=10001
```

### 3c. Create Render.com Auto-Build File (optional)

Create `render.yaml` in root:

```yaml
services:
  - type: web
    name: cloud-arena-proxy
    env: python
    plan: free
    buildCommand: echo "No build"
    startCommand: python proxy_server.py
    envVars:
      - key: PORT
        value: 10000
      - key: GODOT_PORT
        value: 10001
```

### 3d. Deploy

1. Click "Create Web Service"
2. Render will start the deployment
3. Wait for it to finish (should take 2-3 minutes)
4. You'll get a public URL like: `https://cloud-arena-proxy-xxxx.onrender.com`

**Save this URL - you'll need it for game clients.**

---

## Step 4: Deploy Godot Server on Render

Godot server deployment on free tier is more complex because:
1. Godot executable is large (~100 MB)
2. Need to compile or include pre-built binary
3. Free tier has limited resources

### Option A: Use Render's Build Packs (Simple)

1. Create `godot_wrapper.sh`:

```bash
#!/bin/bash
# Download Godot if not present
if [ ! -f "Godot_v4.7-stable_win64.exe/Godot_v4.7-stable_win64_console.exe" ]; then
    # For Render.com Linux environment, use Linux export instead
    # This is a placeholder - actual Godot Linux binary needed
    echo "Starting Godot server..."
fi

export PORT=10001
export GODOT_PORT=10001

# Start Godot (would need Linux binary on Render)
# Godot_v4.7-stable_linux.x86_64 --headless --path godot
```

### Option B: Use Docker Container (Advanced)

Create `Dockerfile`:

```dockerfile
FROM ubuntu:22.04

# Install dependencies
RUN apt-get update && apt-get install -y \
    libgl1-mesa-glx \
    libxinerama1 \
    libxi6 \
    libxrandr2 \
    libxcursor1 \
    alsa-utils

# Copy Godot Linux binary (you need to provide this)
COPY Godot_v4.7-stable_linux.x86_64 /app/godot

# Copy project
COPY godot/ /app/godot/

WORKDIR /app

ENV PORT=10001
EXPOSE 10001

CMD ["./godot", "--headless", "--path", "./godot"]
```

Then:
1. Push Docker image to Docker Hub
2. In Render, create Docker service pointing to image
3. Set environment variables

### Option C: Use Render Custom Runtime

For now, **recommended approach for free tier:**
- Run only proxy server on Render (web service)
- Run Godot locally or on separate server with better resources
- Game clients connect to Render proxy URL

---

## Step 5: Update Game Config for Production

Edit `godot/scripts/game/ServerConfig.gd`:

```gdscript
# Change this line in load_production_config():
var server_host = "cloud-arena-proxy-xxxx.onrender.com"  # Use your Render URL
```

Then rebuild Android APK:

```bash
# In Godot editor or build system:
# Export → Android → Select Cloud_Arena_Final.apk
```

---

## Step 6: Test Through Render Proxy

### From Local Machine

```python
import urllib.request

# Test health check
url = "https://your-render-url.onrender.com/health"
response = urllib.request.urlopen(url, timeout=5)
print(response.read())  # Should print "OK - Cloud Arena Proxy"

# Test room registration
import json
data = json.dumps({
    "code": "123456",
    "host_ip": "127.0.0.1",
    "port": 10001,
    "host_name": "TestHost",
    "max_players": 8,
    "current_players": 1
}).encode()

req = urllib.request.Request(
    "https://your-render-url.onrender.com/registry/rooms/register",
    data=data,
    headers={'Content-Type': 'application/json'},
    method='POST'
)
response = urllib.request.urlopen(req, timeout=5)
print(response.read())  # Should show {"ok": true}
```

### From Game Client

1. Launch Godot game with production config
2. Create room (Player 1)
3. Launch second instance
4. Join room using 6-digit code (Player 2)
5. Verify both players sync

---

## Step 7: Monitor and Troubleshoot

### Check Render Logs

In Render dashboard:
1. Click on `cloud-arena-proxy` service
2. Go to "Logs" tab
3. Watch for errors

### Common Issues

| Issue | Solution |
|-------|----------|
| "502 Bad Gateway" | Godot server not running or unreachable |
| "Connection refused" | PORT env var not set correctly |
| "Timeout" | Render server sleeping (free tier) |
| Clients can't connect | Check firewall, verify HTTPS/WSS |

### Render Free Tier Gotchas

- **Spins down after 15 min inactivity** - First request will be slow
- **No persistent storage** - Room registry resets on restart
- **Limited CPU/memory** - May not support 8 players with lag
- **No static IP** - Use DNS name instead

---

## Step 8: Enable Room Registry Persistence (Optional)

For production, persist room registry to database:

### Add PostgreSQL to Render

1. In Render dashboard: "New" → "PostgreSQL"
2. Create free instance
3. Copy connection string
4. Update `proxy_server.py` to use PostgreSQL instead of in-memory

```python
import psycopg2

# Connect to Render PostgreSQL
conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
# Replace rooms dict with database queries
```

---

## Step 9: Deploy Android APK

After confirming server works:

1. Build APK with Render URL in ServerConfig
2. Install on Android device:
   ```bash
   adb install build/Cloud_Arena_Final.apk
   ```
3. Launch game
4. Create/join room
5. Test multiplayer

---

## Production Checklist

- [ ] GitHub repository created and pushed
- [ ] Render.com account created
- [ ] Proxy server deployed to Render
- [ ] Render URL obtained and tested
- [ ] ServerConfig updated with Render URL
- [ ] APK rebuilt with production URL
- [ ] Local multiplayer test passed
- [ ] Production URL multiplayer test passed
- [ ] Error logging configured
- [ ] Monitoring set up (optional)

---

## Deployment Cost

**Render.com Free Tier:**
- 1 Web Service: Free
- 500 hours/month
- 0.5 GB RAM
- Shared CPU
- Auto-spin down after 15 min inactivity

**Estimated cost for production:** $7-15/month for paid tier (always-on)

---

## Rollback Procedure

If deployment fails:

1. In Render dashboard, go to service
2. Click "Deployments" tab
3. Find previous working version
4. Click "Re-Deploy"
5. Confirm

---

## Next Steps

1. **Local testing** - Verify local multiplayer works with this code
2. **GitHub push** - Push code to GitHub
3. **Render setup** - Follow steps above
4. **Production testing** - Test with real clients through Render URL
5. **APK distribution** - Build final APK and distribute

---

**Ready for deployment!**

For support:
- Check Render.com documentation: https://render.com/docs
- Check Godot documentation: https://docs.godotengine.org
- Review proxy_server.py source code for endpoint details

