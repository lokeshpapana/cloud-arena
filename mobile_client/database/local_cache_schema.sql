-- CloudArena Mobile Client: Local SQLite Cache Schema
-- Stores match history and compression stats for offline viewing
-- Syncs with Firebase when internet available

-- Matches table (primary local storage)
CREATE TABLE IF NOT EXISTS matches (
    match_id TEXT PRIMARY KEY,
    room_id TEXT,
    started_at TEXT,
    ended_at TEXT,
    player_uid TEXT,
    
    -- Compression stats (aggregated from server)
    technique TEXT,
    avg_fps REAL DEFAULT 0.0,
    avg_cpu REAL DEFAULT 0.0,
    avg_ram REAL DEFAULT 0.0,
    compression_ratio REAL DEFAULT 1.0,
    
    -- NEW: Measured socket timing (not simulated)
    total_transfer_time_ms REAL DEFAULT 0.0,
    avg_encode_ms REAL DEFAULT 0.0,
    avg_decode_ms REAL DEFAULT 0.0,
    avg_send_ms REAL DEFAULT 0.0,
    avg_recv_ms REAL DEFAULT 0.0,
    socket_timing_measured INTEGER DEFAULT 0,  -- 1 if measured, 0 if simulated
    
    -- Bytes
    total_bytes_original INTEGER DEFAULT 0,
    total_bytes_compressed INTEGER DEFAULT 0,
    
    -- Sync status
    synced INTEGER DEFAULT 0,
    synced_at TEXT,
    
    -- Timestamps
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_matches_synced ON matches(synced);
CREATE INDEX IF NOT EXISTS idx_matches_player ON matches(player_uid);
CREATE INDEX IF NOT EXISTS idx_matches_started ON matches(started_at);

-- Leaderboard cache (synced from Firebase)
CREATE TABLE IF NOT EXISTS leaderboard_kills (
    user_id TEXT PRIMARY KEY,
    display_name TEXT,
    kills INTEGER DEFAULT 0,
    deaths INTEGER DEFAULT 0,
    kd_ratio REAL DEFAULT 0.0,
    updated_at TEXT,
    
    -- Cache metadata
    cached_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS leaderboard_compression (
    technique TEXT PRIMARY KEY,
    avg_ratio REAL DEFAULT 0.0,
    sample_count INTEGER DEFAULT 0,
    updated_at TEXT,
    
    -- Cache metadata
    cached_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- Room discovery cache (temporary, cleared on app close)
CREATE TABLE IF NOT EXISTS rooms_cache (
    room_id TEXT PRIMARY KEY,
    host TEXT,
    status TEXT,
    current_players INTEGER,
    max_players INTEGER,
    docker_ip TEXT,
    docker_port INTEGER,
    compression_mode TEXT,
    created_at TEXT,
    
    -- Cache metadata
    cached_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- User profile (local + Firebase sync)
CREATE TABLE IF NOT EXISTS user_profile (
    uid TEXT PRIMARY KEY,
    display_name TEXT,
    email TEXT,
    total_matches INTEGER DEFAULT 0,
    total_playtime_minutes INTEGER DEFAULT 0,
    last_seen TEXT,
    
    -- Sync status
    synced INTEGER DEFAULT 0,
    synced_at TEXT,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- Pending sync queue (for offline changes)
CREATE TABLE IF NOT EXISTS sync_queue (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    table_name TEXT,
    record_id TEXT,
    operation TEXT,  -- 'INSERT', 'UPDATE', 'DELETE'
    payload TEXT,    -- JSON
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    retry_count INTEGER DEFAULT 0
);

CREATE INDEX IF NOT EXISTS idx_sync_queue_table ON sync_queue(table_name);
CREATE INDEX IF NOT EXISTS idx_sync_queue_created ON sync_queue(created_at);

-- App settings
CREATE TABLE IF NOT EXISTS app_settings (
    key TEXT PRIMARY KEY,
    value TEXT,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- Insert default settings
INSERT OR IGNORE INTO app_settings (key, value) VALUES ('firebase_last_sync', '1970-01-01T00:00:00Z');
INSERT OR IGNORE INTO app_settings (key, value) VALUES ('auto_sync_enabled', '1');
INSERT OR IGNORE INTO app_settings (key, value) VALUES ('cache_max_age_hours', '24');
