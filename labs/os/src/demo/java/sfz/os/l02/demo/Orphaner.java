package sfz.os.l02.demo;

import java.util.concurrent.TimeUnit;

/**
 * A JVM that leaves orphans. Each round runs {@code sh -c 'sleep 1 & exit 0'}: the shell starts {@code sleep}
 * in the background and exits at once, so {@code sleep} loses its parent. Then the program lists the processes.
 *
 * <p>Run it as PID 1 of a container, with and without {@code docker run --init}, and count the zombies.
 */
public class Orphaner {
    public static void main(String[] args) throws Exception {
        int rounds = args.length > 0 ? Integer.parseInt(args[0]) : 1;
        for (int i = 0; i < rounds; i++) {
            new ProcessBuilder("sh", "-c", "sleep 1 & exit 0").inheritIO().start().waitFor();
        }
        TimeUnit.SECONDS.sleep(3);   // each sleep ends after 1 s, and nobody waits for it
        new ProcessBuilder("ps", "-o", "pid,ppid,stat,cmd").inheritIO().start().waitFor();
    }
}
