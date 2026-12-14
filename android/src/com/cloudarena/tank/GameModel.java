package com.cloudarena.tank;

import org.json.JSONArray;
import org.json.JSONObject;
import java.util.ArrayList;
import java.util.List;

public class GameModel {
    public static class Player {
        public String playerId;
        public String name;
        public String color;
        public float x;
        public float y;
        public float vx;
        public float vy;
        public float angle;
        public boolean isHuman;
        public boolean isHost;
        public boolean connected;
        public float latencyMs;

        public static Player fromJson(JSONObject obj) {
            Player p = new Player();
            p.playerId = obj.optString("player_id", "");
            p.name = obj.optString("name", "Unknown");
            p.color = obj.optString("color", "#00FFCC");
            p.x = (float) obj.optDouble("x", 400.0);
            p.y = (float) obj.optDouble("y", 300.0);
            p.vx = (float) obj.optDouble("vx", 0.0);
            p.vy = (float) obj.optDouble("vy", 0.0);
            p.angle = (float) obj.optDouble("angle", 0.0);
            p.isHuman = obj.optBoolean("is_human", true);
            p.isHost = obj.optBoolean("is_host", false);
            p.connected = obj.optBoolean("connected", true);
            p.latencyMs = (float) obj.optDouble("latency_ms", 0.0);
            return p;
        }
    }

    public static class GameState {
        public String roomId;
        public long tick;
        public double serverTime;
        public float arenaWidth = 800.0f;
        public float arenaHeight = 600.0f;
        public int playerCount;
        public int humanCount;
        public int simulatedCount;
        public List<Player> players = new ArrayList<>();

        public static GameState fromJson(JSONObject obj) {
            GameState s = new GameState();
            s.roomId = obj.optString("room_id", "");
            s.tick = obj.optLong("tick", 0);
            s.serverTime = obj.optDouble("server_time", 0.0);
            s.arenaWidth = (float) obj.optDouble("arena_width", 800.0);
            s.arenaHeight = (float) obj.optDouble("arena_height", 600.0);
            s.playerCount = obj.optInt("player_count", 0);
            s.humanCount = obj.optInt("human_count", 0);
            s.simulatedCount = obj.optInt("simulated_count", 0);

            JSONArray arr = obj.optJSONArray("players");
            if (arr != null) {
                for (int i = 0; i < arr.length(); i++) {
                    JSONObject pObj = arr.optJSONObject(i);
                    if (pObj != null) {
                        s.players.add(Player.fromJson(pObj));
                    }
                }
            }
            return s;
        }
    }
}
