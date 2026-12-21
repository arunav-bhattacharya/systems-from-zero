"""Measured output of the Cassandra box of shard-02: cassandra:5.0.9, env/cassandra-cluster.yml, three nodes,
compose project shard-02, on the test Mac (Apple M2 Max). Raw output: nodetool ring, the token select and
nodetool getendpoints. Used by brief/gen/shard02.py."""

RING = {
 "tokens": "48",
 "token": "`-4994511478997274402`",
 "walk": ("Clockwise, the next tokens belong to `.4`, `.3`, `.3`, `.4` and `.2`. The walk keeps `.4` and `.3`, skips the two repeats, and ends on `.2`."),
 "flow_label": "the walk clockwise to three different nodes: .4, .3, then .2 after two skipped tokens.",
 "flow": [
  ("A-1001", "its Murmur3 token", "sky"),
  ("next token", "node .4: copy 1", "acc"),
  ("next token", "node .3: copy 2", "lilac"),
  ("skip .3 and .4", "node .2: copy 3", "lilac"),
 ],
 "expect": """```text
$ nodetool status
UN  172.22.0.2  95.88 KiB   16      100.0%  ...  rack1
UN  172.22.0.3  85.08 KiB   16      100.0%  ...  rack1
UN  172.22.0.4  114.62 KiB  16      100.0%  ...  rack1

$ cqlsh -e "SELECT account_id, token(account_id) FROM payments.balances;"
 account_id | system.token(account_id)
------------+--------------------------
     A-1001 |     -4994511478997274402
     A-2002 |      1517767796525818520
     M-0042 |      5210081981202411406

$ nodetool ring      (the lines after the token of A-1001)
172.22.0.4  ...  -4740732655297478488
172.22.0.3  ...  -4450706929153599254
172.22.0.3  ...  -4024420427872469864
172.22.0.4  ...  -3593408946941801780
172.22.0.2  ...  -3326691513446041243

$ nodetool getendpoints payments balances A-1001
172.22.0.4
172.22.0.3
172.22.0.2
```

The ring has 48 tokens, 16 for each node. The token of a key is the same on each cluster. The addresses and the node tokens differ on yours, so your walk can differ. `nodetool getendpoints` lists the walk in order.""",
}
