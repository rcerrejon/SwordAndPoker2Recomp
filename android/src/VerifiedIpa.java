package org.swordandpoker.recomp;

import java.io.*;
import java.security.*;
import java.util.Arrays;

final class VerifiedIpa {
    static final String NAME = "SwordAndPoker2.ipa";
    // Only the audited, unencrypted ARMv6 archive is enabled on Android.
    static final long SIZE = 117316145L;
    static final String SHA256 = "41eafd5161c26ba610500087ca63feceffa23ea5bba5c7085ca2e2494cf0df7a";

    static void check(InputStream input, OutputStream copy) throws IOException {
        MessageDigest sha;
        try {
            sha = MessageDigest.getInstance("SHA-256");
        } catch (NoSuchAlgorithmException e) {
            throw new AssertionError(e);
        }
        byte[] buffer = new byte[128 * 1024];
        long size = 0;
        for (int n; (n = input.read(buffer)) != -1;) {
            size += n;
            if (size > SIZE) throw new IOException("Unexpected IPA size.");
            sha.update(buffer, 0, n);
            if (copy != null) copy.write(buffer, 0, n);
        }
        byte[] expected = new byte[32];
        for (int i = 0; i < expected.length; i++) {
            expected[i] = (byte)Integer.parseInt(SHA256.substring(i*2, i*2+2), 16);
        }
        if (size != SIZE || !Arrays.equals(expected, sha.digest())) {
            throw new IOException("Unsupported file. Select the verified Sword & Poker 2 v1.0 IPA.");
        }
    }

    static void install(InputStream input, File directory) throws IOException {
        if (input == null) throw new IOException("Unable to open the selected file.");
        File temp = File.createTempFile("import-", ".tmp", directory);
        try {
            try (FileOutputStream stream = new FileOutputStream(temp)) {
                check(input, stream);
                stream.getFD().sync();
            }
            // Same-directory rename on Android preserves the previous IPA on failure.
            if (!temp.renameTo(new File(directory, NAME))) throw new IOException("Could not save IPA.");
        } finally {
            temp.delete();
        }
    }
}
