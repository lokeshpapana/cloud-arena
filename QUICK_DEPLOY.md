# ⚡ Quick Deploy Guide - CloudArena

## 🎯 Your Firebase Project is Ready!

**Project Details:**
- Project ID: `cloudarena-16ac5`
- Project Number: `918276954594`
- Region: `nam5` (North America)
- Auth: Email/Password + Google Sign-In ✅

---

## 🚀 Deploy in 3 Steps (15 minutes)

### Step 1: Download Firebase Service Account (5 min)

1. Click this link: [Firebase Service Accounts](https://console.firebase.google.com/project/cloudarena-16ac5/settings/serviceaccounts/adminsdk)
2. Click **"Generate new private key"** button
3. Click **"Generate key"** in confirmation dialog
4. Save the downloaded JSON file as:
   ```
   firebase-service-account.json
   ```
5. Move it to this folder:
   ```
   c:\Users\lokes\OneDrive\Documents\Custom Office Templates\CloudArena\
   ```

### Step 2: Enable Realtime Database (3 min)

1. Go to: [Realtime Database](https://console.firebase.google.com/project/cloudarena-16ac5/database)
2. Click **"Create Database"**
3. Choose location: **United States (us-central1)**
4. Start in **"Test mode"** (we'll secure it later)
5. Click **"Enable"**

### Step 3: Deploy with PowerShell (7 min)

Open PowerShell in this folder and run:

```powershell
# Allow script execution (one-time setup)
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass

# Deploy CloudArena
.\deploy.ps1
```

The script will:
- ✅ Check Docker installation
- ✅ Verify Firebase credentials
- ✅ Build 3 Docker containers
- ✅ Start all services
- ✅ Run health checks

---

## ✅ Verify Deployment

After deployment completes, run:

```powershell
.\test_deployment.ps1
```

Expected output:
```
✓ Monitor API Health: PASS
✓ Compression API Health: PASS
✓ Game Server: running
✓ Port 7777: open
✓ Firebase: connected
✓ Room Creation: PASS
```

---

## 🎮 Test Your First Room

### Create a Room
```powershell
curl -X POST http://localhost:8901/api/rooms/create `
  -H "Content-Type: application/json" `
  -d '{\"host_uid\":\"player1\",\"display_name\":\"Alice\"}'
```

Expected response:
```json
{
  "room_id": "ABC123",
  "status": "waiting",
  "host_uid": "player1",
  "current_players": 1,
  "can_start_match": false,
  "message": "Room created. Waiting for players..."
}
```

### Join the Room
```powershell
curl -X POST http://localhost:8901/api/rooms/ABC123/join `
  -H "Content-Type: application/json" `
  -d '{\"player_uid\":\"player2\",\"display_name\":\"Bob\"}'
```

### Set Ready
```powershell
curl -X POST http://localhost:8901/api/rooms/ABC123/ready `
  -H "Content-Type: application/json" `
  -d '{\"player_uid\":\"player1\",\"ready\":true}'
```

### Start Match (when all ready)
```powershell
curl -X POST http://localhost:8901/api/rooms/ABC123/start `
  -H "Content-Type: application/json" `
  -d '{\"host_uid\":\"player1\"}'
```

---

## 📊 View Data in Firebase Console

After creating rooms, view real-time data:

1. Go to: [Firebase Realtime Database](https://console.firebase.google.com/project/cloudarena-16ac5/database/data)
2. You'll see:
   ```
   /rooms
     /ABC123
       - room_id: "ABC123"
       - status: "waiting"
       - current_players: 2
       - ready_count: 1
       - players/
         - player1: {display_name: "Alice", ready: true}
         - player2: {display_name: "Bob", ready: false}
   ```

---

## 🛠️ Common Commands

### View Logs
```powershell
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f monitor-api
docker-compose logs -f game-server
docker-compose logs -f compression-api
```

### Restart Services
```powershell
docker-compose restart
```

### Stop Services
```powershell
docker-compose down
```

### Rebuild After Code Changes
```powershell
docker-compose down
docker-compose build
docker-compose up -d
```

---

## 🔐 Secure Your Database (Before Production)

After testing, secure your Realtime Database:

1. Go to: [Database Rules](https://console.firebase.google.com/project/cloudarena-16ac5/database/rules)
2. Replace with:

```json
{
  "rules": {
    "rooms": {
      "$room_id": {
        ".read": true,
        ".write": "auth != null",
        "players": {
          "$uid": {
            ".write": "$uid === auth.uid || data.parent().child('host_uid').val() === auth.uid"
          }
        }
      }
    },
    "matches": {
      "$match_id": {
        ".read": "auth != null",
        ".write": "auth != null",
        "per_player": {
          "$uid": {
            ".read": "$uid === auth.uid",
            ".write": "$uid === auth.uid"
          }
        }
      }
    },
    "leaderboards": {
      ".read": true,
      ".write": "auth != null"
    }
  }
}
```

3. Click **"Publish"**

---

## 📱 Next: Mobile App Setup

See: `FIREBASE_SETUP_GUIDE.md` section **"Mobile App Configuration"**

You'll need:
1. Download `google-services.json` for Android
2. Configure Flutter Firebase
3. Build and test mobile client

---

## 🆘 Troubleshooting

### "Docker not found"
- Install Docker Desktop: https://www.docker.com/products/docker-desktop/
- Restart computer after installation

### "Permission denied" on firebase-service-account.json
- Verify file exists in correct location
- Check file is not corrupted (should be ~2KB JSON file)
- Try re-downloading from Firebase Console

### "Port already in use"
- Check what's using the port: `netstat -ano | findstr :8901`
- Kill the process or change port in .env file

### "Firebase not connected"
- Verify Realtime Database is enabled (not just Firestore)
- Check database URL in Firebase Console
- Verify service account JSON is valid

### "Server not found" when creating room
- Check game-server container is running: `docker-compose ps`
- View game-server logs: `docker-compose logs game-server`
- Verify port 7777 is open: `Test-NetConnection localhost -Port 7777`

---

## 📈 Performance Tips

**Free Tier Limits:**
- 100 simultaneous connections
- 1 GB stored data
- 10 GB/month bandwidth

**Optimization:**
- Room auto-cleanup after 1 hour inactive
- Match history limited to last 100 games per player
- Compression metrics aggregated (not per-frame)

**Monitoring:**
```powershell
# Check Firebase usage
# Go to: https://console.firebase.google.com/project/cloudarena-16ac5/usage

# Check Docker resource usage
docker stats
```

---

## 🎯 Success Checklist

After deployment, verify:

- [ ] 3 Docker containers running
- [ ] All ports accessible (7777, 8901, 8080)
- [ ] Firebase connected (check /health endpoint)
- [ ] Can create room successfully
- [ ] Can join room and see real-time updates in Firebase Console
- [ ] Server health check works (try with Docker stopped)
- [ ] Ready states update in Firebase
- [ ] Can start match when all players ready

---

## 🚀 Production Deployment

Ready for cloud? Deploy to:

**Option 1: Oracle Cloud (FREE)**
- Always Free Tier: 2 VMs (1/8 OCPU, 1 GB RAM each)
- Guide: See `FIREBASE_SETUP_GUIDE.md`

**Option 2: DigitalOcean ($5/month)**
- 1 GB RAM, 1 vCPU droplet
- One-click Docker setup

**Option 3: Google Cloud Run (FREE tier)**
- Automatic scaling
- 2 million requests/month free

---

## 📞 Need Help?

1. Check logs: `docker-compose logs -f`
2. Review `FIREBASE_SETUP_GUIDE.md`
3. Check `IMPLEMENTATION_CHECKLIST.md` for feature status
4. Test endpoints: `.\test_deployment.ps1`

---

**You're all set! Start deploying! 🎮**
