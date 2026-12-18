package org.swordandpoker.recomp;

import java.io.*;
import java.security.*;
import java.util.Arrays;

/** Private, version-specific snapshots. No external storage or document provider. */
final class SaveSnapshots {
    static final int SIZE = 512016;
    private static final int HASH_SIZE = 32;
    final File live;
    private final File folder;

    SaveSnapshots(File files) {
        live = new File(files, "touchHLE_sandbox/jp.gaiagames.SwordAndPoker2WW/Documents/game_data.bin");
        folder = new File(files, "save-backups");
    }

    File[] list() {
        File[] entries = folder.listFiles(f -> f.isFile() && f.getName().endsWith(".snapshot"));
        if (entries == null) return new File[0];
        Arrays.sort(entries, (a, b) -> Long.compare(b.lastModified(), a.lastModified()));
        return entries;
    }

    private static byte[] hash(byte[] bytes) {
        try {
            return MessageDigest.getInstance("SHA-256").digest(bytes);
        } catch (NoSuchAlgorithmException e) {
            throw new AssertionError(e);
        }
    }

    private static byte[] read(File file, boolean snapshot) throws IOException {
        byte[] data = new byte[SIZE];
        try (DataInputStream in = new DataInputStream(new FileInputStream(file))) {
            in.readFully(data);
            if (snapshot) {
                byte[] expected = new byte[HASH_SIZE];
                in.readFully(expected);
                if (!MessageDigest.isEqual(expected, hash(data))) throw new IOException("Backup checksum mismatch.");
            }
            if (in.read() != -1) throw new IOException("Unexpected save length.");
        } catch (EOFException e) {
            throw new IOException("Incomplete save file.", e);
        }
        // The v1.0 header starts with the observed little-endian size and marker.
        if (data[0] != 0x10 || data[1] != (byte)0xd0 || data[2] != 7 || data[3] != 0 ||
            data[4] != 3 || data[5] != 0 || data[6] != 0 || data[7] != 0) {
            throw new IOException("Unexpected save header.");
        }
        return data;
    }

    private static void write(File destination, byte[] bytes, boolean snapshot) throws IOException {
        File temp = File.createTempFile("save-", ".tmp", destination.getParentFile());
        try {
            try (FileOutputStream stream = new FileOutputStream(temp)) {
                stream.write(bytes);
                if (snapshot) stream.write(hash(bytes));
                stream.getFD().sync();
            }
            if (!temp.renameTo(destination)) throw new IOException("Could not replace save file.");
        } finally {
            temp.delete();
        }
    }

    void create() throws IOException {
        if (!live.isFile()) throw new IOException("No saved progress yet.");
        byte[] data = read(live, false);
        if (!folder.isDirectory() && !folder.mkdirs()) throw new IOException("Backup folder unavailable.");
        write(new File(folder, java.util.UUID.randomUUID() + ".snapshot"), data, true);
    }

    void restore(File selected) throws IOException {
        if (!folder.equals(selected.getParentFile())) throw new IOException("Unknown backup.");
        byte[] data = read(selected, true);
        if (live.exists()) create();
        File documents = live.getParentFile();
        if (!documents.isDirectory() && !documents.mkdirs()) throw new IOException("Save folder unavailable.");
        write(live, data, false);
    }
}
