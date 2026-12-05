package org.telegram.mod;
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
                } else if (body) code.append(l).append("\n");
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
            js.evaluate("const api={mod:'Sasqrmod',author:'RedmikTechOfficial',toast:s=>Native.toast(String(s)),ui:{enableSnowfall:()=>Native.snow(true),disableSnowfall:()=>Native.snow(false)}};\n" + code + "\nif(typeof onEnable==='function')onEnable(api);");
        } catch (Exception e) { e.printStackTrace(); }
    }

    public static void initAll(Context c) {
        File dir = new File(c.getFilesDir(), "sasqrmod_plugins");
        if (!dir.exists()) dir.mkdirs();
        File def = new File(dir, "new_year.plugin");
        if (!def.exists()) {
            try (FileWriter fw = new FileWriter(def)) {
                fw.write("nameofplugin=New Year Snow\ncreator=RedmikTechOfficial\nicon=ic_snow.png\n---\nfunction onEnable(api){api.ui.enableSnowfall();}");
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
}