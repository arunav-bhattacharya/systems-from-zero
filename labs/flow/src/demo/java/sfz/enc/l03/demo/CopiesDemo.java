package sfz.enc.l03.demo;

import java.util.Random;

/**
 * Six copies of a program change one after the other. 10,000 customers have a phone number, and then each one makes some
 * changes. Each change goes to a random copy. How many numbers are gone? -Pargs="keep" runs the repaired old program.
 */
public class CopiesDemo {
    static final int COPIES = 6, CUSTOMERS = 10_000;

    static double gone(int newCopies, int changes, String way, Random dice) throws Exception {
        int gone = 0;
        for (int c = 0; c < CUSTOMERS; c++) {
            String doc = SaveDemo.EDITH;
            for (int i = 0; i < changes; i++) {
                boolean isNew = dice.nextInt(COPIES) < newCopies;
                doc = SaveDemo.change(isNew ? "keep" : way, doc, "text", i % 2 == 0 ? "large" : "normal");
            }
            if (!doc.contains("phone")) gone++;
        }
        return 100.0 * gone / CUSTOMERS;
    }

    public static void main(String[] args) throws Exception {
        String way = args.length == 0 ? "old" : args[0];
        Random dice = new Random(7);
        System.out.println("new copies   1 change   2 changes   5 changes");
        for (int n = 1; n <= COPIES; n++) {
            System.out.printf("   %d of 6  %8.1f%% %10.1f%% %10.1f%%%n",
                    n, gone(n, 1, way, dice), gone(n, 2, way, dice), gone(n, 5, way, dice));
        }
    }
}
