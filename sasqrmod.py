import os

M, U = "TMessagesProj/src/main/java/org/telegram/mod", "TMessagesProj/src/main/java/org/telegram/ui/Components"
for d in [M, U, ".github/workflows"]: os.makedirs(d, exist_ok=True)

open(f"{U}/SnowfallView.java", "w", encoding="utf-8").write("""package org.telegram.ui.Components;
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
}""")

open(f"{M}/SasqrEngine.java", "w", encoding="utf-8").write("""package org.telegram.mod;
import android.app.AlertDialog; import android.content.Context; import android.view.View; import android.widget.Toast;
import app.cash.quickjs.QuickJs; import java.io.*; import org.telegram.messenger.ApplicationLoader;
import org.telegram.ui.Components.SnowfallView;

public class SasqrEngine {
    public static SnowfallView snowView;
    private static boolean pendingSnow = false;
    public interface Bridge { void toast(String s); void snow(boolean on); }

    public static void attachSnow(SnowfallView v) {
        snowView = v;
        if (v != null) v.setVisibility(pendingSnow ? View.VISIBLE : View.GONE);
    }

    public static void runFile(Context c, File f) {
        try (BufferedReader r = new BufferedReader(new FileReader(f)); QuickJs js = QuickJs.create()) {
            String l, name = f.getName(), creator = "RedmikTechOfficial", icon = "";
            StringBuilder code = new StringBuilder(); boolean body = false;
            while ((l = r.readLine()) != null) {
                if (l.trim().equals("---")) { body = true; continue; }
                if (!body && l.contains("=")) {
                    String[] kv = l.split("=", 2);
                    if (kv[0].trim().equalsIgnoreCase("nameofplugin")) name = kv[1].trim();
                    else if (kv[0].trim().equalsIgnoreCase("creator")) creator = kv[1].trim();
                    else if (kv[0].trim().equalsIgnoreCase("icon")) icon = kv[1].trim();
                } else if (body) code.append(l).append("\\n");
            }
            js.set("Native", Bridge.class, new Bridge() {
                public void toast(String s) {
                    if (ApplicationLoader.applicationContext != null)
                        Toast.makeText(ApplicationLoader.applicationContext, s, Toast.LENGTH_SHORT).show();
                }
                public void snow(boolean on) {
                    pendingSnow = on;
                    if (snowView != null) snowView.post(() -> snowView.setVisibility(on ? View.VISIBLE : View.GONE));
                }
            });
            js.evaluate("const api={mod:'Sasqrmod',author:'RedmikTechOfficial',toast:s=>Native.toast(String(s)),ui:{enableSnowfall:()=>Native.snow(true),disableSnowfall:()=>Native.snow(false)}};\\n" + code + "\\nif(typeof onEnable==='function')onEnable(api);");
        } catch (Exception e) { e.printStackTrace(); }
    }

    public static void initAll(Context c) {
        File dir = new File(c.getFilesDir(), "sasqrmod_plugins");
        if (!dir.exists()) dir.mkdirs();
        File def = new File(dir, "new_year.plugin");
        if (!def.exists()) {
            try (FileWriter fw = new FileWriter(def)) {
                fw.write("nameofplugin=New Year Snow\\ncreator=RedmikTechOfficial\\nicon=ic_snow.png\\n---\\nfunction onEnable(api){api.ui.enableSnowfall();}");
            } catch (Exception ignored) {}
        }
        File[] list = dir.listFiles((d, n) -> n.endsWith(".plugin"));
        if (list != null) for (File f : list) runFile(c, f);
    }

    public static void installFromChat(Context c, File src) {
        new AlertDialog.Builder(c)
            .setTitle("Sasqrmod • Установка плагина")
            .setMessage("Установить плагин " + src.getName() + "?")
            .setPositiveButton("Установить", (d, w) -> {
                try {
                    File dst = new File(new File(c.getFilesDir(), "sasqrmod_plugins"), src.getName());
                    try (InputStream in = new FileInputStream(src); OutputStream out = new FileOutputStream(dst)) {
                        byte[] b = new byte[4096]; int n; while ((n = in.read(b)) > 0) out.write(b, 0, n);
                    }
                    runFile(c, dst);
                    Toast.makeText(c, "Плагин активирован!", Toast.LENGTH_SHORT).show();
                } catch (Exception e) { Toast.makeText(c, "Ошибка установки", Toast.LENGTH_SHORT).show(); }
            }).setNegativeButton("Отмена", null).show();
    }
}""")

open("new_year.plugin", "w", encoding="utf-8").write("nameofplugin=New Year Snow\ncreator=RedmikTechOfficial\nicon=ic_snow.png\n---\nfunction onEnable(api) {\n    api.toast(\"С Новым Годом от RedmikTechOfficial! 🎄\");\n    api.ui.enableSnowfall();\n}")
open(".github/workflows/build.yml", "w", encoding="utf-8").write("name: Build Sasqrmod\non: [push, workflow_dispatch]\njobs:\n  build:\n    runs-on: ubuntu-latest\n    steps:\n      - uses: actions/checkout@v4\n      - uses: actions/setup-java@v4\n        with: { java-version: '17', distribution: 'temurin' }\n      - run: chmod +x gradlew && ./gradlew assembleDebug\n      - uses: actions/upload-artifact@v4\n        with: { name: Sasqrmod-by-RedmikTechOfficial, path: TMessagesProj/build/outputs/apk/debug/*.apk }")

def patch(path, mark, add, after=True):
    if not os.path.exists(path): return print(f"[-] Не найден: {path}")
    s = open(path, "r", encoding="utf-8").read()
    if add.strip() not in s and mark in s:
        open(path, "w", encoding="utf-8").write(s.replace(mark, (mark + "\n" + add) if after else (add + "\n" + mark), 1))
        print(f"[+] Пропатчен: {path}")

patch("TMessagesProj/build.gradle", "dependencies {", "    implementation 'app.cash.quickjs:quickjs-android:0.9.2'")
patch("TMessagesProj/src/main/java/org/telegram/messenger/ApplicationLoader.java", "super.onCreate();", "        org.telegram.mod.SasqrEngine.initAll(this);")
patch("TMessagesProj/src/main/java/org/telegram/ui/DialogsActivity.java", "return fragmentView;", "        org.telegram.ui.Components.SnowfallView s = new org.telegram.ui.Components.SnowfallView(context); s.setClickable(false); ((android.widget.FrameLayout) fragmentView).addView(s); org.telegram.mod.SasqrEngine.attachSnow(s);", False)
patch("TMessagesProj/src/main/java/org/telegram/ui/ChatActivity.java", "AndroidUtilities.openForView(message,", "        if (file != null && file.getName().toLowerCase().endsWith(\".plugin\")) { org.telegram.mod.SasqrEngine.installFromChat(getParentActivity(), file); return; }", False)
patch("TMessagesProj/src/main/res/values/strings.xml", ">Telegram<", ">Sasqrmod<")
print("✅ Готово! Sasqrmod (by RedmikTechOfficial) настроен.")
