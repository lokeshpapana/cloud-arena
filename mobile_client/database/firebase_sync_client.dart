// CloudArena Mobile Client: Firebase + SQLite Sync Module
// Flutter/Dart implementation for cross-platform (Android/iOS)

import 'dart:async';
import 'dart:convert';
import 'package:sqflite/sqflite.dart';
import 'package:path/path.dart';
import 'package:firebase_auth/firebase_auth.dart';
import 'package:firebase_database/firebase_database.dart';

class LocalMatchCache {
  static Database? _db;
  static final FirebaseDatabase _firebaseDb = FirebaseDatabase.instance;
  static final FirebaseAuth _auth = FirebaseAuth.instance;

  /// Initialize local SQLite database
  static Future<void> init() async {
    if (_db != null) return;

    final databasePath = await getDatabasesPath();
    final path = join(databasePath, 'cloudarena_cache.db');

    _db = await openDatabase(
      path,
      version: 1,
      onCreate: (db, version) async {
        // Execute schema from local_cache_schema.sql
        // (In production, load from assets)
        await db.execute('''
          CREATE TABLE matches (
            match_id TEXT PRIMARY KEY,
            room_id TEXT,
            started_at TEXT,
            ended_at TEXT,
            player_uid TEXT,
            technique TEXT,
            avg_fps REAL DEFAULT 0.0,
            avg_cpu REAL DEFAULT 0.0,
            avg_ram REAL DEFAULT 0.0,
            compression_ratio REAL DEFAULT 1.0,
            total_transfer_time_ms REAL DEFAULT 0.0,
            avg_encode_ms REAL DEFAULT 0.0,
            avg_decode_ms REAL DEFAULT 0.0,
            avg_send_ms REAL DEFAULT 0.0,
            avg_recv_ms REAL DEFAULT 0.0,
            socket_timing_measured INTEGER DEFAULT 0,
            total_bytes_original INTEGER DEFAULT 0,
            total_bytes_compressed INTEGER DEFAULT 0,
            synced INTEGER DEFAULT 0,
            synced_at TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
          )
        ''');

        await db.execute('''
          CREATE TABLE leaderboard_kills (
            user_id TEXT PRIMARY KEY,
            display_name TEXT,
            kills INTEGER DEFAULT 0,
            deaths INTEGER DEFAULT 0,
            kd_ratio REAL DEFAULT 0.0,
            updated_at TEXT,
            cached_at TEXT DEFAULT CURRENT_TIMESTAMP
          )
        ''');

        await db.execute('''
          CREATE TABLE leaderboard_compression (
            technique TEXT PRIMARY KEY,
            avg_ratio REAL DEFAULT 0.0,
            sample_count INTEGER DEFAULT 0,
            updated_at TEXT,
            cached_at TEXT DEFAULT CURRENT_TIMESTAMP
          )
        ''');

        await db.execute('''
          CREATE TABLE sync_queue (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            table_name TEXT,
            record_id TEXT,
            operation TEXT,
            payload TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            retry_count INTEGER DEFAULT 0
          )
        ''');

        print('[LocalCache] Database initialized');
      },
    );
  }

  /// Cache a match locally
  static Future<void> cacheMatch(Map<String, dynamic> match) async {
    await init();
    await _db!.insert(
      'matches',
      match,
      conflictAlgorithm: ConflictAlgorithm.replace,
    );
    print('[LocalCache] Match cached: ${match['match_id']}');
  }

  /// Get all matches for current user
  static Future<List<Map<String, dynamic>>> getMatches({int limit = 50}) async {
    await init();
    final user = _auth.currentUser;
    if (user == null) return [];

    return await _db!.query(
      'matches',
      where: 'player_uid = ?',
      whereArgs: [user.uid],
      orderBy: 'started_at DESC',
      limit: limit,
    );
  }

  /// Get match by ID
  static Future<Map<String, dynamic>?> getMatch(String matchId) async {
    await init();
    final results = await _db!.query(
      'matches',
      where: 'match_id = ?',
      whereArgs: [matchId],
    );
    return results.isNotEmpty ? results.first : null;
  }

  /// Sync unsynced matches to Firebase
  static Future<void> syncToFirebase() async {
    await init();
    final user = _auth.currentUser;
    if (user == null) {
      print('[LocalCache] Cannot sync: not authenticated');
      return;
    }

    // Get unsynced matches
    final unsynced = await _db!.query(
      'matches',
      where: 'synced = 0',
    );

    print('[LocalCache] Syncing ${unsynced.length} matches to Firebase');

    for (var match in unsynced) {
      try {
        // Push to Firebase
        final ref = _firebaseDb.ref('matches/${match['match_id']}');
        await ref.set({
          'room_id': match['room_id'],
          'started_at': match['started_at'],
          'ended_at': match['ended_at'],
          'players': [user.uid],
          'compression_stats': {
            'technique': match['technique'],
            'avg_fps': match['avg_fps'],
            'avg_cpu': match['avg_cpu'],
            'avg_ram': match['avg_ram'],
            'compression_ratio': match['compression_ratio'],
            'total_bytes_original': match['total_bytes_original'],
            'total_bytes_compressed': match['total_bytes_compressed'],
            'avg_encode_ms': match['avg_encode_ms'],
            'avg_decode_ms': match['avg_decode_ms'],
            'total_transfer_time_ms': match['total_transfer_time_ms'],
            'socket_timing': {
              'measured': match['socket_timing_measured'] == 1,
              'avg_send_ms': match['avg_send_ms'],
              'avg_recv_ms': match['avg_recv_ms'],
            }
          }
        });

        // Mark as synced
        await _db!.update(
          'matches',
          {'synced': 1, 'synced_at': DateTime.now().toIso8601String()},
          where: 'match_id = ?',
          whereArgs: [match['match_id']],
        );

        print('[LocalCache] Synced: ${match['match_id']}');
      } catch (e) {
        print('[LocalCache] Sync failed for ${match['match_id']}: $e');
        // Queue for retry
        await _queueForRetry('matches', match['match_id'], 'UPDATE', match);
      }
    }
  }

  /// Sync leaderboard from Firebase to local cache
  static Future<void> syncLeaderboardFromFirebase() async {
    await init();

    try {
      // Sync kills leaderboard
      final killsRef = _firebaseDb.ref('leaderboards/kills');
      final killsSnapshot = await killsRef.orderByChild('kills').limitToLast(100).get();

      if (killsSnapshot.exists) {
        final Map<dynamic, dynamic> killsData = killsSnapshot.value as Map<dynamic, dynamic>;
        
        // Clear old cache
        await _db!.delete('leaderboard_kills');

        // Insert new data
        for (var entry in killsData.entries) {
          final data = entry.value as Map<dynamic, dynamic>;
          await _db!.insert('leaderboard_kills', {
            'user_id': data['user_id'],
            'display_name': data['display_name'] ?? 'Unknown',
            'kills': data['kills'] ?? 0,
            'deaths': data['deaths'] ?? 0,
            'kd_ratio': data['kd_ratio'] ?? 0.0,
            'updated_at': data['updated_at'],
          });
        }
        print('[LocalCache] Kills leaderboard synced: ${killsData.length} entries');
      }

      // Sync compression leaderboard
      final compRef = _firebaseDb.ref('leaderboards/compression_efficiency');
      final compSnapshot = await compRef.get();

      if (compSnapshot.exists) {
        final Map<dynamic, dynamic> compData = compSnapshot.value as Map<dynamic, dynamic>;
        
        await _db!.delete('leaderboard_compression');

        for (var entry in compData.entries) {
          final data = entry.value as Map<dynamic, dynamic>;
          await _db!.insert('leaderboard_compression', {
            'technique': data['technique'],
            'avg_ratio': data['avg_ratio'] ?? 0.0,
            'sample_count': data['sample_count'] ?? 0,
            'updated_at': data['updated_at'],
          });
        }
        print('[LocalCache] Compression leaderboard synced: ${compData.length} entries');
      }
    } catch (e) {
      print('[LocalCache] Leaderboard sync failed: $e');
    }
  }

  /// Get cached leaderboard (kills)
  static Future<List<Map<String, dynamic>>> getLeaderboardKills({int limit = 100}) async {
    await init();
    return await _db!.query(
      'leaderboard_kills',
      orderBy: 'kills DESC',
      limit: limit,
    );
  }

  /// Get cached leaderboard (compression)
  static Future<List<Map<String, dynamic>>> getLeaderboardCompression() async {
    await init();
    return await _db!.query(
      'leaderboard_compression',
      orderBy: 'avg_ratio DESC',
    );
  }

  /// Auto-sync (call periodically in background)
  static Future<void> autoSync() async {
    await syncToFirebase();
    await syncLeaderboardFromFirebase();
    print('[LocalCache] Auto-sync complete');
  }

  /// Queue failed operation for retry
  static Future<void> _queueForRetry(
    String tableName,
    String recordId,
    String operation,
    Map<String, dynamic> payload,
  ) async {
    await _db!.insert('sync_queue', {
      'table_name': tableName,
      'record_id': recordId,
      'operation': operation,
      'payload': jsonEncode(payload),
    });
  }

  /// Process sync queue (retry failed operations)
  static Future<void> processSyncQueue() async {
    await init();
    final queue = await _db!.query('sync_queue', orderBy: 'created_at ASC');

    for (var item in queue) {
      try {
        // Retry the operation
        // (Simplified: actual implementation would dispatch by operation type)
        await syncToFirebase();

        // Remove from queue
        await _db!.delete('sync_queue', where: 'id = ?', whereArgs: [item['id']]);
      } catch (e) {
        // Increment retry count
        await _db!.update(
          'sync_queue',
          {'retry_count': (item['retry_count'] as int) + 1},
          where: 'id = ?',
          whereArgs: [item['id']],
        );
      }
    }
  }

  /// Close database
  static Future<void> close() async {
    await _db?.close();
    _db = null;
  }
}
