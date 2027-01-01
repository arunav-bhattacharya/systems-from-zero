package sfz.os.l02.demo;

import java.util.ArrayList;
import java.util.List;

/**
 * The photo shop of the film of lesson os-02. It has three paid orders in its memory, and each one
 * needs 200 ms to save.
 *
 *   java Snapbook.java          SIGTERM runs the shutdown hook: the program saves its open orders, then it ends
 *   java Snapbook.java nohook   the same program without the hook
 */
public class Snapbook {
    public static void main(String[] args) throws InterruptedException {
        List<Integer> open = new ArrayList<>(List.of(1041, 1042, 1043));
        if (args.length == 0) {
            Runtime.getRuntime().addShutdownHook(new Thread(() -> {
                System.out.println("please stop: no new orders");
                for (int order : open) {
                    pause(200);                                   // the work: write one order
                    System.out.println("order " + order + " saved");
                }
            }));
        }
        System.out.println("Snapbook is number " + ProcessHandle.current().pid() + ", open orders: " + open);
        Thread.sleep(600_000);
    }

    static void pause(long ms) {
        try {
            Thread.sleep(ms);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }
}
