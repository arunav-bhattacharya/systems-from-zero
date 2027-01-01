import sfz.store.l04.BPlusTree;

/** The small tree of the film: the finished BPlusTree of the lab with 4 keys in a page (order 5). It prints all pages after each new key. */
class Tree {
    static void show(BPlusTree t, long k) {
        t.put(k, "row " + k); t.checkInvariants();
        System.out.println("+ " + k + "  levels " + t.getHeight() + ", pages " + t.getPageCount());
        for (var level : t.levels()) System.out.println("    " + level);
    }
    public static void main(String[] a) {
        var t = new BPlusTree(5);
        for (long k : new long[]{10, 20, 40, 30, 25}) show(t, k);
        System.out.println("== more keys, until the page of signs is full");
        for (long k : new long[]{50, 60, 70, 80, 90, 100, 110, 120}) show(t, k);
    }
}
