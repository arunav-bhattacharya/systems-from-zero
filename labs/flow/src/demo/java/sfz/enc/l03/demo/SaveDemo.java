package sfz.enc.l03.demo;

import com.fasterxml.jackson.databind.DeserializationFeature;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.node.ObjectNode;
import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.SQLException;
import java.util.List;
import java.util.concurrent.CyclicBarrier;
import java.util.concurrent.Executors;

/**
 * Edith makes the letters of the app larger. Three programs save this one change, and the phone number stays or goes.
 * It needs PostgreSQL: docker compose -f env/postgres.yml up -d --wait. SFZ_PG_URL points it to another place.
 *   -Pargs="old"     read the record, change it, write all of it
 *   -Pargs="keep"    the same with a tree, which also keeps the unknown fields
 *   -Pargs="field"   change one field in the database
 *   -Pargs="old two" two programs at the same moment: one changes the letters, one the language
 */
public class SaveDemo {
    /** What the old program knows. It has no phone. */
    record Settings(String lang, String text) {}

    static final String URL = System.getenv().getOrDefault("SFZ_PG_URL", "jdbc:postgresql://localhost:5432/sfz");
    static final String EDITH = "{\"lang\": \"en\", \"text\": \"normal\", \"phone\": \"01632 960142\"}";
    static final ObjectMapper json = new ObjectMapper()
            .disable(DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES);   // as in many web frameworks

    /** The old program: only the two fields of Settings come back. */
    static String old(String stored, String field, String value) throws Exception {
        Settings s = json.readValue(stored, Settings.class);
        s = field.equals("text") ? new Settings(s.lang(), value) : new Settings(value, s.text());
        return json.writeValueAsString(s);
    }

    /** The repaired one: a tree holds all fields, also the unknown ones. */
    static String keep(String stored, String field, String value) throws Exception {
        ObjectNode s = (ObjectNode) json.readTree(stored);
        s.put(field, value);
        return json.writeValueAsString(s);
    }

    static String change(String way, String stored, String field, String value) throws Exception {
        return way.equals("old") ? old(stored, field, value) : keep(stored, field, value);
    }

    static Connection open() throws SQLException { return DriverManager.getConnection(URL, "sfz", "sfz"); }

    static String read(Connection db) throws SQLException {
        try (var st = db.createStatement(); var rs = st.executeQuery("SELECT settings FROM customers WHERE id = 42")) {
            rs.next();
            return rs.getString(1);
        }
    }

    static void writeAll(Connection db, String doc) throws SQLException {
        try (var st = db.prepareStatement("UPDATE customers SET settings = ?::jsonb WHERE id = 42")) {
            st.setString(1, doc);
            st.executeUpdate();
        }
    }

    static void writeField(Connection db, String field, String value) throws SQLException {
        try (var st = db.prepareStatement("UPDATE customers SET settings = jsonb_set(settings, ?::text[], to_jsonb(?::text)) WHERE id = 42")) {
            st.setString(1, "{" + field + "}");
            st.setString(2, value);
            st.executeUpdate();
        }
    }

    /** Two programs, each with its own connection. Both wait at a gate, and then they send their commands together. */
    static void bothAtOnce() throws Exception {
        var gate = new CyclicBarrier(2);
        try (var two = Executors.newFixedThreadPool(2)) {
            var a = two.submit(() -> { try (Connection db = open()) { gate.await(); writeField(db, "text", "large"); } return null; });
            var b = two.submit(() -> { try (Connection db = open()) { gate.await(); writeField(db, "lang", "fr"); } return null; });
            a.get();
            b.get();
        }
    }

    static void edith(Connection db) throws SQLException {
        try (var st = db.createStatement()) {
            st.execute("CREATE TABLE IF NOT EXISTS customers (id bigint PRIMARY KEY, name text NOT NULL, settings jsonb NOT NULL)");
            st.execute("INSERT INTO customers (id, name, settings) VALUES (42, 'Edith', '" + EDITH + "')"
                    + " ON CONFLICT (id) DO UPDATE SET settings = excluded.settings");
        }
    }

    public static void main(String[] args) throws Exception {
        List<String> a = List.of(args);
        String way = a.isEmpty() ? "old" : a.get(0);
        boolean two = a.contains("two");
        try (Connection db = open()) {
            edith(db);
            System.out.println("before: " + read(db));
            if (way.equals("field")) {
                if (two) bothAtOnce();
                else writeField(db, "text", "large");
            } else {
                String first = read(db), second = read(db);        // with "two", both read before one writes
                if (way.equals("old")) System.out.println("reads:  " + json.readValue(first, Settings.class));
                writeAll(db, change(way, first, "text", "large"));
                if (two) writeAll(db, change(way, second, "lang", "fr"));
            }
            System.out.println("after:  " + read(db));
        }
    }
}
