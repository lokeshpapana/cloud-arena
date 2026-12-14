package com.cloudarena.tank;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.graphics.RectF;
import android.util.AttributeSet;
import android.view.MotionEvent;
import android.view.View;

public class ArenaView extends View {
    public interface InputCallback {
        void onMovementInput(float dx, float dy, float angle);
    }

    private GameModel.GameState state;
    private String myPlayerId = "";
    private InputCallback inputCallback;

    // Paints
    private final Paint bgPaint = new Paint();
    private final Paint borderPaint = new Paint();
    private final Paint gridPaint = new Paint();
    private final Paint tankPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint treadPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint turretPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint textPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint hudPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint joystickBasePaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint joystickKnobPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint localRingPaint = new Paint(Paint.ANTI_ALIAS_FLAG);

    // Joystick state
    private float jCenterX = 200f;
    private float jCenterY = 0f; // calculated on size changed
    private float jKnobX = 200f;
    private float jKnobY = 0f;
    private float jRadius = 140f;
    private float jKnobRadius = 60f;
    private boolean isDraggingJoystick = false;
    private int activePointerId = -1;

    // Last input
    private float lastDx = 0f;
    private float lastDy = 0f;
    private float lastAngle = 0f;

    public ArenaView(Context context) {
        super(context);
        init();
    }

    public ArenaView(Context context, AttributeSet attrs) {
        super(context, attrs);
        init();
    }

    private void init() {
        bgPaint.setColor(Color.parseColor("#080D1A"));

        borderPaint.setColor(Color.parseColor("#00FFCC"));
        borderPaint.setStyle(Paint.Style.STROKE);
        borderPaint.setStrokeWidth(4f);

        gridPaint.setColor(Color.parseColor("#152238"));
        gridPaint.setStrokeWidth(1.5f);

        treadPaint.setColor(Color.parseColor("#1A202C"));
        treadPaint.setStyle(Paint.Style.FILL);

        turretPaint.setColor(Color.parseColor("#FFFFFF"));
        turretPaint.setStrokeWidth(6f);
        turretPaint.setStrokeCap(Paint.Cap.ROUND);

        textPaint.setColor(Color.WHITE);
        textPaint.setTextSize(26f);
        textPaint.setTextAlign(Paint.Align.CENTER);

        hudPaint.setColor(Color.parseColor("#00FFCC"));
        hudPaint.setTextSize(30f);

        joystickBasePaint.setColor(Color.argb(90, 0, 255, 204));
        joystickBasePaint.setStyle(Paint.Style.FILL_AND_STROKE);
        joystickBasePaint.setStrokeWidth(3f);

        joystickKnobPaint.setColor(Color.argb(220, 0, 255, 204));
        joystickKnobPaint.setStyle(Paint.Style.FILL);

        localRingPaint.setColor(Color.parseColor("#00FFCC"));
        localRingPaint.setStyle(Paint.Style.STROKE);
        localRingPaint.setStrokeWidth(3f);
    }

    public void setInputCallback(InputCallback callback) {
        this.inputCallback = callback;
    }

    public void setMyPlayerId(String id) {
        this.myPlayerId = id;
    }

    public void updateState(GameModel.GameState newState) {
        this.state = newState;
        postInvalidate();
    }

    @Override
    protected void onSizeChanged(int w, int h, int oldw, int oldh) {
        super.onSizeChanged(w, h, oldw, oldh);
        jCenterX = w * 0.25f;
        jCenterY = h - 220f;
        jKnobX = jCenterX;
        jKnobY = jCenterY;
        jRadius = Math.min(w * 0.18f, 150f);
        jKnobRadius = jRadius * 0.45f;
    }

    @Override
    protected void onDraw(Canvas canvas) {
        super.onDraw(canvas);
        int w = getWidth();
        int h = getHeight();

        // 1. Clear Background
        canvas.drawRect(0, 0, w, h, bgPaint);

        if (state == null) {
            textPaint.setTextSize(36f);
            canvas.drawText("Connecting to CloudArena Server...", w / 2f, h / 2f, textPaint);
            textPaint.setTextSize(26f);
            return;
        }

        // 2. Compute Arena Viewport (Aspect ratio 800x600)
        float arenaAreaHeight = h - 320f; // Leave space for joystick and controls
        float scale = Math.min((float) w / state.arenaWidth, arenaAreaHeight / state.arenaHeight);
        float offsetX = (w - (state.arenaWidth * scale)) / 2f;
        float offsetY = 80f; // Below HUD

        // Draw Arena Grid
        canvas.save();
        canvas.translate(offsetX, offsetY);
        canvas.scale(scale, scale);

        // Grid lines
        for (float x = 0; x <= state.arenaWidth; x += 100f) {
            canvas.drawLine(x, 0, x, state.arenaHeight, gridPaint);
        }
        for (float y = 0; y <= state.arenaHeight; y += 100f) {
            canvas.drawLine(0, y, state.arenaWidth, y, gridPaint);
        }

        // Border walls
        canvas.drawRect(0, 0, state.arenaWidth, state.arenaHeight, borderPaint);

        // 3. Draw Players (Tanks)
        float tankR = 18f;
        for (GameModel.Player p : state.players) {
            if (!p.connected) continue;

            canvas.save();
            canvas.translate(p.x, p.y);

            // Highlight ring around my own tank
            if (p.playerId.equals(myPlayerId)) {
                canvas.drawCircle(0, 0, tankR + 10f, localRingPaint);
            }

            // Rotate by tank angle
            canvas.rotate(p.angle);

            // Left Tread
            canvas.drawRoundRect(new RectF(-tankR - 4f, -tankR - 2f, -tankR + 4f, tankR + 2f), 3f, 3f, treadPaint);
            // Right Tread
            canvas.drawRoundRect(new RectF(tankR - 4f, -tankR - 2f, tankR + 4f, tankR + 2f), 3f, 3f, treadPaint);

            // Tank Body
            try {
                tankPaint.setColor(Color.parseColor(p.color));
            } catch (Exception e) {
                tankPaint.setColor(Color.parseColor("#00FFCC"));
            }
            canvas.drawRoundRect(new RectF(-tankR, -tankR, tankR, tankR), 6f, 6f, tankPaint);

            // Gun Barrel pointing forward (in rotation)
            canvas.drawLine(0, 0, 0, -tankR - 14f, turretPaint);
            // Turret Center Dome
            canvas.drawCircle(0, 0, 8f, treadPaint);

            canvas.restore(); // Undo rotation

            // Player Label (Host / Name)
            String label = (p.isHost ? "★ " : "") + p.name;
            if (p.playerId.equals(myPlayerId)) label += " (YOU)";
            canvas.drawText(label, p.x, p.y - tankR - 16f, textPaint);
        }

        canvas.restore(); // Undo arena transform

        // 4. Draw HUD at Top
        hudPaint.setTextSize(26f);
        hudPaint.setColor(Color.parseColor("#00FFCC"));
        String hudText = "Room: " + state.roomId + " | Players: " + state.playerCount +
                " (Human: " + state.humanCount + ", Bots: " + state.simulatedCount + ")";
        canvas.drawText(hudText, 30f, 50f, hudPaint);

        // 5. Draw Touch Joystick in Bottom Half
        canvas.drawCircle(jCenterX, jCenterY, jRadius, joystickBasePaint);
        canvas.drawCircle(jKnobX, jKnobY, jKnobRadius, joystickKnobPaint);
        hudPaint.setTextSize(22f);
        hudPaint.setColor(Color.parseColor("#88A0C0"));
        canvas.drawText("DRAG JOYSTICK TO MOVE", jCenterX - 110f, jCenterY + jRadius + 45f, hudPaint);
    }

    @Override
    public boolean onTouchEvent(MotionEvent event) {
        int action = event.getActionMasked();
        int index = event.getActionIndex();

        switch (action) {
            case MotionEvent.ACTION_DOWN:
            case MotionEvent.ACTION_POINTER_DOWN:
                float x = event.getX(index);
                float y = event.getY(index);
                float dist = (float) Math.hypot(x - jCenterX, y - jCenterY);
                if (dist <= jRadius * 1.8f && !isDraggingJoystick) {
                    isDraggingJoystick = true;
                    activePointerId = event.getPointerId(index);
                    updateJoystick(x, y);
                    return true;
                }
                break;

            case MotionEvent.ACTION_MOVE:
                if (isDraggingJoystick) {
                    int pIdx = event.findPointerIndex(activePointerId);
                    if (pIdx != -1) {
                        updateJoystick(event.getX(pIdx), event.getY(pIdx));
                        return true;
                    }
                }
                break;

            case MotionEvent.ACTION_UP:
            case MotionEvent.ACTION_POINTER_UP:
                if (isDraggingJoystick && event.getPointerId(index) == activePointerId) {
                    resetJoystick();
                    return true;
                }
                break;

            case MotionEvent.ACTION_CANCEL:
                resetJoystick();
                break;
        }
        return super.onTouchEvent(event);
    }

    private void updateJoystick(float touchX, float touchY) {
        float dx = touchX - jCenterX;
        float dy = touchY - jCenterY;
        float dist = (float) Math.hypot(dx, dy);

        if (dist > jRadius) {
            jKnobX = jCenterX + (dx / dist) * jRadius;
            jKnobY = jCenterY + (dy / dist) * jRadius;
            dist = jRadius;
        } else {
            jKnobX = touchX;
            jKnobY = touchY;
        }

        float normDx = dx / jRadius;
        float normDy = dy / jRadius;
        float angleDeg = (float) (Math.toDegrees(Math.atan2(dy, dx)) + 90.0);
        if (angleDeg < 0) angleDeg += 360f;

        lastDx = Math.max(-1f, Math.min(1f, normDx));
        lastDy = Math.max(-1f, Math.min(1f, normDy));
        lastAngle = angleDeg;

        if (inputCallback != null) {
            inputCallback.onMovementInput(lastDx, lastDy, lastAngle);
        }
        invalidate();
    }

    private void resetJoystick() {
        isDraggingJoystick = false;
        activePointerId = -1;
        jKnobX = jCenterX;
        jKnobY = jCenterY;
        lastDx = 0f;
        lastDy = 0f;
        if (inputCallback != null) {
            inputCallback.onMovementInput(0f, 0f, lastAngle);
        }
        invalidate();
    }
}
