package org.swordandpoker.recomp;

import org.libsdl.app.SDLActivity;
import android.view.KeyEvent;

public final class Game extends SDLActivity {
    @Override protected String[] getLibraries() {
        return new String[]{"SDL2", "touchHLE"};
    }

    // SDL normally routes Back to its own keyboard queue. Finish this
    // activity so that the guest receives the regular inactive callback.
    @Override public boolean dispatchKeyEvent(KeyEvent event) {
        if (event.getKeyCode() != KeyEvent.KEYCODE_BACK) return super.dispatchKeyEvent(event);
        if (event.getAction() == KeyEvent.ACTION_UP && !event.isCanceled()) finish();
        return true;
    }

    @Override public void onBackPressed() {
        finish();
    }
}
