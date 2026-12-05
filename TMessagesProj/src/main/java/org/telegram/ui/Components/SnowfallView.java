package org.telegram.ui.Components;
import android.content.Context; import android.graphics.*; import android.view.View; import java.util.Random;

public class SnowfallView extends View {
    private float[][] flakes = new float[80][5];
    private final Paint p = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Random rnd = new Random();
    private final int[] colors = {0xFFFF3B30, 0xFF34C759, 0xFF007AFF, 0xFFFFCC00, 0xFFAF52DE};
    private boolean init = false;

    public SnowfallView(Context c) { super(c); }

    @Override
    protected void onDraw(Canvas c) {
        int w = getWidth(), h = getHeight();
        if (w == 0 || h == 0) return;
        if (!init) {
            for (float[] f : flakes) {
                f[0] = rnd.nextFloat() * w; f[1] = rnd.nextFloat() * h;
                f[2] = 2.5f + rnd.nextFloat() * 5f; f[3] = 1.8f + rnd.nextFloat() * 3f;
                f[4] = 130 + rnd.nextInt(125);
            }
            init = true;
        }
        for (float[] f : flakes) {
            p.setColor(Color.WHITE); p.setAlpha((int) f[4]);
            c.drawCircle(f[0], f[1], f[2], p);
            f[1] += f[3]; f[0] += (float) Math.sin(f[1] * 0.02f) * 0.8f;
            if (f[1] > h) { f[1] = -f[2]; f[0] = rnd.nextFloat() * w; }
        }
        float step = w / 15f;
        for (int i = 1; i <= 14; i++) {
            p.setColor(colors[i % colors.length]);
            p.setAlpha((int) (140 + 115 * Math.sin(System.currentTimeMillis() * 0.005 + i)));
            c.drawCircle(i * step, 18f + (float) Math.sin(i * 0.7f) * 8f, 8.5f, p);
        }
        postInvalidateOnAnimation();
    }
}