package sfz.os.l07.demo;

import java.io.BufferedWriter;
import java.io.OutputStreamWriter;
import java.io.PrintWriter;
import java.nio.ByteBuffer;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

/**
 * The night job of a photo shop: one large poster of all photos of the day.
 * The small photos are in the heap. The poster library takes its memory outside the heap (direct buffers).
 * Arguments: the number of photos (10 in the test, 2400 at night), and "watch" to print the memory in place of the log.
 */
public class Poster {
    static final int SMALL = 200 * 1024;      // one small photo, in the heap
    static final int TILE = 128 * 1024;       // its place on the poster, outside the heap

    public static void main(String[] args) throws Exception {
        int photos = Integer.parseInt(args[0]);
        boolean watch = args.length > 1;
        PrintWriter log = new PrintWriter(new BufferedWriter(new OutputStreamWriter(System.out), 8192));   // blocks of 8 KB
        if (watch) memory(0);
        List<byte[]> small = new ArrayList<>();
        List<ByteBuffer> poster = new ArrayList<>();
        for (int n = 1; n <= photos; n++) {
            if (!watch) log.println("resizing photo " + n);
            byte[] original = new byte[1 << 20];                      // the large photo: garbage after this round
            for (int i = 0; i < original.length; i += 4096) original[i] = 1;
            byte[] s = new byte[SMALL];
            System.arraycopy(original, 0, s, 0, SMALL);
            small.add(s);
            ByteBuffer tile = ByteBuffer.allocateDirect(TILE);        // memory outside the heap
            for (int i = 0; i < TILE; i += 4096) tile.put(i, (byte) 1);
            poster.add(tile);
            if (watch && n % 400 == 0) memory(n);
        }
        if (watch) memory(photos);
        log.println("poster is ready: " + photos + " photos");
        log.flush();
    }

    static void memory(int n) throws Exception {
        Runtime r = Runtime.getRuntime();
        long rss = 0;
        for (String line : Files.readAllLines(Path.of("/proc/self/status")))
            if (line.startsWith("VmRSS:")) rss = Long.parseLong(line.replaceAll("[^0-9]", "")) / 1024;
        System.out.printf("photo %4d   heap in use %3d of %d MB   full process %4d MB%n",
                n, (r.totalMemory() - r.freeMemory()) >> 20, r.maxMemory() >> 20, rss);
    }
}
