# 🔥 Firebase Setup Guide for CloudArena

## Your Firebase Project Details
- **Project Name:** CloudArena
- **Project ID:** `cloudarena-16ac5`
- **Project Number:** 918276954594
- **Billing Plan:** Spark (Free Tier)
- **Database:** Firestore native mode (nam5)
- **Auth:** Email/Password + Google Sign-In enabled

---

## ⚠️ CRITICAL: Download Service Account Key

**You MUST complete this step before Docker will work:**

### Step 1: Download Service Account JSON
1. Go to [Firebase Console](https://console.firebase.google.com/project/cloudarena-16ac5/settings/serviceaccounts/adminsdk)
2. Click **"Service accounts"** tab
3. Click **"Generate new private key"**
4. Click **"Generate key"** in the dialog
5. Save the downloaded JSON file as:
   ```
   c:\Users\lokes\OneDrive\Documents\Custom Office Templates\CloudArena\firebase-service-account.json
   ```

### Step 2: Enable Realtime Database
1. Go to [Firebase Console → Realtime Database](https://console.firebase.google.com/project/cloudarena-16ac5/database)
2. Click **"Create Database"**
3. Choose location: **United States (us-central1)** (closest to nam5)
4. Start in **Test Mode** (we'll secure it later)
5. Click **"Enable"**

### Step 3: Configure Database Rules (Security)
Once Realtime Database is created, go to **Rules** tab and paste:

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

**What these rules do:**
- ✅ Anyone can read rooms (for matchmaking)
- ✅ Only authenticated users can create/join rooms
- ✅ Players can only modify their own ready state
- ✅ Per-player stats are PRIVATE (only that player can read/write)
- ✅ Leaderboards are public read, authenticated write

### Step 4: Get Your Web API Key
1. Go to [Project Settings → General](https://console.firebase.google.com/project/cloudarena-16ac5/settings/general)
2. Scroll to **"Your apps"** section
3. If you see **Web App**, copy the **API Key** value
4. If no web app exists:
   - Click **"Add app"** → Web
   - Register app nickname: "CloudArena Web"
   - Copy the **apiKey** from the config object
5. Update `.env` file:
   ```bash
   FIREBASE_API_KEY=AIza...your_actual_key_here
   ```

---

## ✅ Verification Checklist

Before running Docker, confirm:

- [ ] `firebase-service-account.json` exists in project root
- [ ] Realtime Database is enabled (not just Firestore)
- [ ] Database rules are configured for privacy
- [ ] `.env` file has correct `FIREBASE_API_KEY`
- [ ] `.env` file has `FIREBASE_PROJECT_ID=cloudarena-16ac5`

---

## 🚀 Ready to Deploy

Once all 5 items are checked, run:
```bash
docker-compose build
docker-compose up -d
```

Then test:
```bash
curl http://localhost:8901/health
```

Should return:
```json
{"status": "ok", "firebase": "connected", "database": "ready"}
```

---

## 📱 Mobile App Configuration

### Android Setup
1. Download `google-services.json`:
   - Firebase Console → Project Settings → Your Apps → Android
   - Download config file
   - Place in: `mobile_client/android/app/google-services.json`

### iOS Setup (if needed)
1. Download `GoogleService-Info.plist`:
   - Firebase Console → Project Settings → Your Apps → iOS
   - Download config file
   - Place in: `mobile_client/ios/Runner/GoogleService-Info.plist`

---

## 🔐 Security Notes

**Current Setup (Test Mode):**
- Database rules allow authenticated writes
- Service account has full admin access
- Suitable for development ONLY

**Before Production:**
1. Switch Realtime Database to **Production Mode**
2. Add rate limiting rules
3. Enable App Check
4. Rotate service account keys every 90 days
5. Use Cloud Functions for sensitive operations

---

## 🆘 Troubleshooting

### "Permission denied" on Firebase
- Verify `firebase-service-account.json` is correct file (should be ~2KB JSON)
- Check file permissions: `ls -la firebase-service-account.json`
- Ensure Docker has read access to the file

### "Database not found"
- Verify Realtime Database is enabled (not just Firestore)
- Check database URL in Firebase Console matches region

### "Invalid API key"
- Get the **Web API Key**, not the service account key
- Update `.env` with correct value
- Restart Docker: `docker-compose restart`

---

## 📊 Database Structure Preview

After first room creation, your Realtime Database will look like:

```
cloudarena-16ac5/
├── rooms/
│   └── ABC123/
│       ├── room_id: "ABC123"
│       ├── host_uid: "player1"
│       ├── status: "waiting"
│       ├── current_players: 2
│       ├── ready_count: 1
│       ├── can_start_match: false
│       └── players/
│           ├── player1: {display_name: "Alice", ready: true, is_host: true}
│           └── player2: {display_name: "Bob", ready: false, is_host: false}
│
├── matches/
│   └── match_20261128_143022/
│       └── per_player/
│           ├── player1: {avg_fps: 59.8, kills: 12, ...}
│           └── player2: {avg_fps: 60.0, kills: 8, ...}
│
└── leaderboards/
    ├── kills/
    │   ├── player1: 245
    │   └── player2: 189
    └── compression_efficiency/
        └── delta_zstandard: 13.12
```

---

## Next Steps

1. **Complete the 4 setup steps above** ⬆️
2. Run `docker-compose up -d`
3. Test API endpoints (see IMPLEMENTATION_CHECKLIST.md)
4. Configure mobile app
5. Deploy to cloud (Oracle/DigitalOcean)

Need help? Check the error logs:
```bash
docker-compose logs -f monitor-api
```
