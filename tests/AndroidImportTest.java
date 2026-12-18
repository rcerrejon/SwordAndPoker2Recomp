package org.swordandpoker.recomp;

import java.io.*;
import java.nio.file.*;
import java.util.Arrays;

public final class AndroidImportTest {
    private static void reject(InputStream data, File folder) throws Exception {
        try {
            VerifiedIpa.install(data, folder);
            throw new AssertionError("Invalid input accepted");
        } catch (IOException expected) {
            if (folder.list().length != 1) throw new AssertionError("Partial import left behind");
        }
    }

    public static void main(String[] args) throws Exception {
        File folder = new File(args[0]);
        Path previous = new File(folder, VerifiedIpa.NAME).toPath();
        byte[] marker = new byte[]{2, 0, 1, 0};
        Files.write(previous, marker);
        reject(null, folder);
        reject(new ByteArrayInputStream(new byte[64]), folder);
        reject(new InputStream() {
            @Override public int read() throws IOException { throw new IOException("Provider failed"); }
        }, folder);
        for (long extra = 0; extra <= 1; extra++) {
            // Stream zeros to exercise hash and size failures without allocating a large array.
            final long size = VerifiedIpa.SIZE + extra;
            reject(new InputStream() {
                long remaining = size;
                @Override public int read() { return remaining-- > 0 ? 0 : -1; }
                @Override public int read(byte[] b, int off, int len) {
                    if (remaining == 0) return -1;
                    int count = (int)Math.min(len, remaining);
                    Arrays.fill(b, off, off + count, (byte)0);
                    remaining -= count;
                    return count;
                }
            }, folder);
        }
        if (!Arrays.equals(marker, Files.readAllBytes(previous))) {
            throw new AssertionError("Invalid import replaced the previous IPA");
        }
        System.out.println("Android IPA validation passed 5 rejection cases and preserved the prior file.");
        SaveSnapshots store = new SaveSnapshots(folder);
        Files.createDirectories(store.live.getParentFile().toPath());
        byte[] first = new byte[SaveSnapshots.SIZE];
        first[0] = 0x10;
        first[1] = (byte)0xd0;
        first[2] = 7;
        first[4] = 3;
        Files.write(store.live.toPath(), first);
        store.create();
        File snapshot = store.list()[0];
        byte[] next = first.clone();
        next[100] = 42;
        Files.write(store.live.toPath(), next);
        store.restore(snapshot);
        if (store.list().length != 2 || !Arrays.equals(first, Files.readAllBytes(store.live.toPath()))) {
            throw new AssertionError("Restore or pre-restore backup failed");
        }
        byte[] corrupt = Files.readAllBytes(snapshot.toPath());
        corrupt[103] ^= 1;
        Files.write(snapshot.toPath(), corrupt);
        try {
            store.restore(snapshot);
            throw new AssertionError("Corrupt backup accepted");
        } catch (IOException expected) {
            if (!Arrays.equals(first, Files.readAllBytes(store.live.toPath()))) {
                throw new AssertionError("Restore failure altered live data");
            }
        }
        System.out.println("Private backup, restore, rollback copy and checksum tests passed.");
    }
}
