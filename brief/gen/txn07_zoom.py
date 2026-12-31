"""The picture of lesson txn-07 that the reader goes into: the big picture of the film (steps 12 to 17), drawn for the page, at the moment when both databases are prepared
and the line is in the log. One drawing for a wide screen and one for a phone. Each stop has a view, two or three sentences, and a command that shows the same thing.
The commands ran in brief/runs/txn-07/page.py (the part "The commands of the picture")."""
import re
from signmap import Map, signs

NAMES = "database coordinator wal log lock row memory disk two-phase-commit"
SAY = ("The coordinator with its log stands at the top. Below it stand two databases, wallets and payouts. Each one has a row with a lock in its memory, "
       "and a log on its disk with the change and the line PREPARE.")


class World(Map):
    def group(self, stop, side=""):
        self.out.append(f'<g data-act="zoom" data-z="{stop}" data-in="{side}">')

    def end(self): self.out.append("</g>")
    def box(self, x, y, w, h, cls, r=10): self.out.append(f'<rect class="zb {cls}" x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r}"/>')
    def nm(self, x, y, s, anchor="start"): self.out.append(f'<text class="lbl zt" x="{x:g}" y="{y:g}"' + ("" if anchor == "start" else f' text-anchor="{anchor}"') + f'>{s}</text>')


def draw(w, h, co, clog, dbs, ways):
    s = World(w, h, SAY, NAMES); s.acc = 1; V = {"all": [0, 0, w, h]}      # the accent of this picture is the button of the stop
    s.group("all")
    for d, tip, a in ways: s.way(d, tip, a)
    s.end()
    x, y, W, H = co; s.group("co"); s.box(x, y, W, H, "cpl"); s.tile("coordinator", x + 26, y + H / 2, 34); s.nm(x + 52, y + H / 2 + 5, "Coordinator"); s.end(); V["co"] = [x, y, W, H]
    x, y, W, H = clog; s.group("clog"); s.box(x, y, W, H, "cpl"); s.tile("log", x + 26, y + H / 2, 34); s.nm(x + 52, y + H / 2 + 5, "txf-1 COMMIT"); s.end(); V["clog"] = [x, y, W, H]
    for (x, y, W, H), side, name, row, amount, change in zip(dbs, "wc", ("wallets", "payouts"), ("w-17", "m-cafe"), ("100.00", "0.00"), ("−30.00", "+30.00")):
        s.group("db", side); s.box(x, y, W, H, "cl", 14); s.tile("database", x + 24, y + 22, 28); s.nm(x + 44, y + 27, name); s.end()
        ry = y + 44; s.group("row", side); s.box(x + 12, ry, W - 24, 56, "card nd"); (s.tile("memory", x + 34, ry + 28, 26) if W > 200 else None); s.nm(x + (54 if W > 200 else 20), ry + 33, row); s.nm(x + W - 58, ry + 33, amount, "end"); s.end()
        s.group("lock", side); s.tile("lock", x + W - 34, ry + 28, 30); s.end()
        ly = ry + 68; lh = H - 124; s.group("wal", side); s.box(x + 12, ly, W - 24, lh, "card nd"); s.tile("wal", x + 34, ly + 24, 28); s.nm(x + 54, ly + 29, "Log on the disk"); s.nm(x + 26, ly + 60, f"{row} {change}"); s.nm(x + 26, ly + 84, "PREPARE txf-1"); s.end()
        if side == "w": V.update(db=[x, y, W, H], row=[x + 12, ry, W - 24, 56], lock=[x + W - 60, ry, 52, 56], wal=[x + 12, ly, W - 24, lh])
    return {"svg": s.svg(), "views": {k: [round(q, 1) for q in v] for k, v in V.items()}}


wide = draw(700, 380, (250, 10, 200, 50), (250, 70, 200, 50), ((14, 146, 300, 222), (386, 146, 300, 222)),
            [("M244 35C190 35 164 80 164 134", (164, 142), 90), ("M456 35C510 35 536 80 536 134", (536, 142), 90)])
phone = draw(340, 384, (70, 8, 200, 46), (70, 62, 200, 46), ((4, 150, 164, 226), (172, 150, 164, 226)),
             [("M64 31C40 31 30 80 30 138", (30, 146), 90), ("M276 31C300 31 310 80 310 138", (310, 146), 90)])
DC = "docker compose -f env/postgres.yml exec db psql -U sfz -d wallets -c "
ZOOM = {
    "title": "Go into the payment", "lead": "Press a name, or a thing in the picture. The picture goes there and tells you what it is.", "wide": wide, "phone": phone,
    "stops": [
        {"id": "all", "icon": "two-phase-commit", "name": "All", "text": "This is the moment after the decision. Both databases gave their promise, and the line is in the log of the coordinator. Now each database gets the word commit."},
        {"id": "db", "icon": "database", "name": "Database", "near": "[data-in~=w]", "text": "**wallets** is one of the two participants. It works in its memory, and it keeps its log on the disk. After a crash, the log is all that it needs.", "cmd": DC + "'SELECT * FROM wallets ORDER BY id'"},
        {"id": "row", "icon": "row", "name": "Row", "near": "[data-z=row][data-in~=w], [data-z=lock][data-in~=w]", "text": "The **row** still shows 100.00 to everybody. The change of −30.00 is prepared, and nobody can see it before the commit."},
        {"id": "lock", "icon": "lock", "name": "Lock", "near": "[data-z=lock][data-in~=w]", "text": "The **lock** stops each other change of this row. It has no process id, because no session owns a prepared change. It stays after a restart.", "cmd": DC + "'SELECT locktype, mode, granted, pid FROM pg_locks WHERE pid IS NULL'"},
        {"id": "wal", "icon": "wal", "name": "Log of the database", "near": "[data-z=wal][data-in~=w]", "text": "The **log of the database** has the change and the line PREPARE with the id. This line is the promise. PostgreSQL lists each open promise in one view.", "cmd": DC + "'SELECT gid, database FROM pg_prepared_xacts'"},
        {"id": "co", "icon": "coordinator", "name": "Coordinator", "text": "The **coordinator** is the payment service in this job. It asks both databases, hears both answers, and decides. If it stops, the databases wait."},
        {"id": "clog", "icon": "log", "name": "Its own log", "text": "**One line** in this log is the decision. With the line, each database must commit. Without it, each database rolls back. The line waits on a disk, so a crash cannot remove it."},
    ],
    "caption": "The state between phase one and phase two. The amounts are those of the film.",
}
for q in ZOOM["stops"]:      # the sign on the button of the stop
    t = signs(NAMES)[q.pop("icon")]; q["sign"] = re.sub(r'<svg [^>]*>', '<svg viewBox="-12 -12 24 24" aria-hidden="true"><g class="known">', re.sub(r"<title>.*?</title>", "", t).strip(), count=1).replace("</svg>", "</g></svg>").replace('id="kn', f'id="z{q["id"]}kn').replace("url(#kn", f"url(#z{q['id']}kn")
