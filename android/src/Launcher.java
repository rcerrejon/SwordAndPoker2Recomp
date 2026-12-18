package org.swordandpoker.recomp;

import android.app.*;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.view.*;
import android.widget.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.*;

public final class Launcher extends Activity {
    private static final ExecutorService IO = Executors.newSingleThreadExecutor();
    private Button select, launch, saves;
    private TextView status;

    private File ipa() { return new File(getFilesDir(), VerifiedIpa.NAME); }

    private Button button(LinearLayout layout, String label, View.OnClickListener action) {
        Button b = new Button(this);
        b.setText(label);
        b.setOnClickListener(action);
        layout.addView(b);
        return b;
    }

    private void update(String text, boolean busy) {
        status.setText(text);
        select.setEnabled(!busy);
        saves.setEnabled(!busy);
        launch.setEnabled(!busy && ipa().isFile());
    }

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        ScrollView scroll = new ScrollView(this);
        scroll.setFillViewport(true);
        LinearLayout layout = new LinearLayout(this);
        int padding = (int)(24 * getResources().getDisplayMetrics().density);
        layout.setPadding(padding, padding*2, padding, padding*2);
        layout.setOrientation(LinearLayout.VERTICAL);
        layout.setGravity(Gravity.CENTER_VERTICAL);
        TextView title = new TextView(this);
        title.setText("SwordAndPokerRecomp");
        title.setTextSize(24);
        layout.addView(title);
        status = new TextView(this);
        status.setPadding(0,padding,0,padding);
        layout.addView(status);
        select = button(layout, "Select IPA", v -> {
            Intent intent = new Intent(Intent.ACTION_OPEN_DOCUMENT);
            intent.addCategory(Intent.CATEGORY_OPENABLE);
            intent.setType("*/*");
            startActivityForResult(intent, 1);
        });
        launch = button(layout, "Launch", v -> verify(null));
        saves = button(layout, "Save backups", v -> showBackups());
        button(layout, "Last runtime log", v -> showText(false));
        button(layout, "Licenses", v -> showText(true));
        scroll.addView(layout);
        setContentView(scroll);
        update(ipa().isFile() ? "Sword & Poker 2 v1.0 imported."
                : "Select your own unencrypted Sword & Poker 2 v1.0 IPA. A verified copy stays on this device.", false);
    }

    @Override protected void onActivityResult(int request, int result, Intent data) {
        super.onActivityResult(request, result, data);
        if (request == 1 && result == RESULT_OK && data != null && data.getData() != null) {
            verify(data.getData());
        }
    }

    private void verify(Uri source) {
        update("Verifying IPA…", true);
        IO.execute(() -> {
            try (InputStream input = source == null ? new FileInputStream(ipa())
                    : getContentResolver().openInputStream(source)) {
                if (source == null) VerifiedIpa.check(input, null);
                else VerifiedIpa.install(input, getFilesDir());
            } catch (IOException | SecurityException ex) {
                runOnUiThread(() -> update("Verification failed. " + ex.getMessage(), false));
                return;
            }
            runOnUiThread(() -> {
                if (isFinishing() || isDestroyed()) return;
                update("Sword & Poker 2 v1.0 verified.", false);
                if (source == null && hasWindowFocus()) startActivity(new Intent(this, Game.class));
            });
        });
    }

    private void showBackups() {
        SaveSnapshots store = new SaveSnapshots(getFilesDir());
        File[] entries = store.list();
        String[] choices = new String[entries.length + 1];
        choices[0] = "Create backup of all slots";
        java.text.DateFormat format = java.text.DateFormat.getDateTimeInstance();
        for (int i = 0; i < entries.length; i++) {
            choices[i+1] = "Restore " + format.format(new java.util.Date(entries[i].lastModified()));
        }
        new AlertDialog.Builder(this).setTitle("Private backups on this device")
                .setItems(choices, (dialog, index) -> {
                    if (index == 0) saveAction(store, null);
                    else new AlertDialog.Builder(this).setTitle("Restore all slots?")
                            .setMessage("Current progress will be backed up first. Uninstalling removes all local backups.")
                            .setNegativeButton("Cancel", null)
                            .setPositiveButton("Restore", (d, which) -> saveAction(store, entries[index-1]))
                            .show();
                }).setNegativeButton("Close", null).show();
    }

    private void saveAction(SaveSnapshots store, File restore) {
        update("Checking save…", true);
        IO.execute(() -> {
            try {
                if (restore == null) store.create();
                else store.restore(restore);
                runOnUiThread(() -> update(restore == null
                        ? "Private backup created." : "All slots restored.", false));
            } catch (IOException e) {
                runOnUiThread(() -> update("Save operation failed. " + e.getMessage(), false));
            }
        });
    }

    private void showText(boolean licenses) {
        String text;
        try (InputStream in = licenses ? getAssets().open("NOTICES.txt")
                : openFileInput("touchHLE_log.txt")) {
            if (!licenses) in.skip(Math.max(0, in.available() - 32768));
            ByteArrayOutputStream bytes = new ByteArrayOutputStream();
            byte[] buf = new byte[8192];
            for (int n; (n = in.read(buf)) != -1;) bytes.write(buf, 0, n);
            text = new String(bytes.toByteArray(), StandardCharsets.UTF_8);
        } catch (IOException e) {
            text = "No data available yet.";
        }
        new AlertDialog.Builder(this).setTitle(licenses ? "Licenses" : "Recent runtime log")
                .setMessage(text).setPositiveButton("Close", null).show();
    }
}
