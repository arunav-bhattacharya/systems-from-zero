# shard-09 Inside a search cluster: OpenSearch nodes, shards and replicas (format 2)

Generator: `brief/gen/shard09.py`. Record: `content/lessons/shard-09.json`. No stage.

## What changed

- 5 parts, as before; headings shortened to 40 characters. Part 3 "Writes hit one shard, searches all" is index 2 and
  keeps the video `query-then-fetch`.
- New keys: `format`, `before` (store-08, shard-03, shard-07), `analogy`, `in_your_world`, `mistake`. Removed:
  `opening`, `closing`, `flashcards`, the stepper. `compare` is a table (MongoDB vs OpenSearch).
- Shorter (the request was to fix length): about 1,800 words of prose, from about 3,000. The Elasticsearch fork and
  licence history, the 31 GB compressed-pointer rule, the 0.99^10 tail-latency sum and the yaml listing are out.
- Analogy: the encyclopedia of the video, tied to the "index at the back" of found-01 (rule 7). Kept, because it is the
  nearest known picture and the video uses it.
- Lab: same file, 10 tests; no lab code, test or solution changed. Steps kept at 5; hints shortened.
- Minutes: 65, an estimate: prose 14, try boxes 22, lab 15, quiz 5, drill 5, video 4.5, worked and compare 2.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Shards | Six copies on three nodes, never two of one shard | System (placement) | Q6: things that have a place: shard copies on nodes. Flat cards, not isometric: a grid shows the rule more clearly |
| 2 Manager | Two of three votes elect a new manager | Sequence | Q4: three nodes in turns; the order (lost, vote, manager, publish) is the point |
| 3 Search | A search asks each shard, then fetches one page | Sequence | Q4: the scatter-gather query, as the brief asks: query each shard, merge, fetch |
| 4 Node leaves | Yellow for a minute, then copies, then green | Flow | Q5: one cluster through five stages |
| 5 Sizing | (none) | no figure | Five settings with the same three properties: a table |

figshot: 0 problems; light and dark looked at.

## Measured on the test Mac (Apple M2 Max), OpenSearch 3.9.0 (image opensearchproject/opensearch:3.9.0)

`docker compose -p shard-09 -f env/opensearch-cluster.yml -f <scratch>/port09.yml` (os1/os2/os3 on 55940/55941/55942
with `!override`); the boxes were run with the ports changed and with the wrapper for `docker compose`; `down -v` at
the end. Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-shard-05/s09/`.

| Fact | Result |
|---|---|
| Cluster up | 20.9 s; merchants script green |
| Nodes | three, cluster_manager,data, heap 512mb; manager os2 |
| Shards | 0p os3 / 0r os1, 1p os1 / 1r os2, 2p os2 / 2r os3; docs 6, 2, 4; M-0042 in shard 2; routing_num_shards 768 |
| Stop manager (box) | term 2 -> 3, version 19 -> 21, both survivors name os1, green with 3 nodes after up |
| Stop manager, 3 runs (`stop -t 0`) | new manager after 0.4, 0.3, 0.3 s |
| Pause manager, 3 runs | new manager answered after 63.1 s each run |
| Fault detection defaults | leader/follower check interval 1000ms, timeout 10000ms, retry 3; publish timeout 30000ms; adaptive replica selection true |
| Write and refresh | `total 2, successful 2`, `_primary_term 4` (after my extra failovers); 0 hits before refresh, GET found; 1 hit after |
| Ranking | plain: M-0045 0.769, M-0042 0.566; dfs: M-0042 0.929, M-0045 0.850 |
| Deep page | `from=9995&size=10`: `Result window is too large, from + size must be less than or equal to: [10000] but was [10005]` |
| Node leaves (box) | yellow, 2 unassigned, 2 delayed, NODE_LEFT; count 13; shard 2 primary moved to os2; green on 2 nodes; back to 3 |
| Green on two nodes, 3 runs | 61.2, 60.3, 61.2 s after the stop |
| Defaults | 1 shard / 1 replica for a bare index; max_result_window 10000; delayed_timeout 1m; refresh 1s; watermarks 85/90/95%; max_shards_per_node 1000; recovery 41943040b; vm.max_map_count 262144; heap 512mb, compressed oops true; "enforcing bootstrap checks" |
| Lab | solution 10/10 pass; stubs 10 completed, 9 failed |

From sources read now (docs.opensearch.org, latest): shard size 10–50 GB and default replica (Introduction); quorum of
eligible nodes and split-brain prevention (Voting and quorums); dedicated cluster manager nodes, heap half the RAM with
Xms = Xmx, vm.max_map_count 262144, no swap, bootstrap checks fail the start (Installing OpenSearch); translog
durability `request` fsyncs on primary and replicas before the ack (Index settings); query_then_fetch vs
dfs_query_then_fetch (Search API); max_result_window and search_after (Paginate).

## Removed claims

| Claim | Reason |
|---|---|
| Manager checks each node once a second, removes it after three misses | replaced by the measured defaults (interval 1 s, timeout 10 s, 3 retries) |
| 0.99^10 = 90% tail-latency example | arithmetic with no measure; cut for length |
| Heap at most about 31 GB for compressed pointers | no source read; the run shows only "compressed ... [true]" at 512 MB |
| OpenSearch fork of Elasticsearch 7.10.2 (2021), Elastic License 2.0 and AGPLv3 (2024) | no source read now; cut |
| Sequence numbers and primary terms of each operation | cut for length |
| Merges, flush, Lucene commit details | cut for length |

## Spoken lines of the video `query-then-fetch` that the new text no longer supports

None wrong. The lines on the write (`total 2, successful 2`), query then fetch, the 50,000 hits, max result window,
search after and the dfs ranking agree with the runs. "Say each shard answers in time 99% of the time ... about 90%"
is no longer in the text (arithmetic only, not wrong).

## Checks

- `python3 site/validate.py content/lessons/shard-09.json`: 0 errors, 1 warning (info).
- `figshot.cjs shard-09`: 0 problems.

## Not tested

- The boxes on the default ports 9200–9202 (the runs used 55940–55942 and a wrapper for Compose).
- A red cluster (two nodes lost); `_split`; dedicated cluster manager nodes; TLS.
- The lab stubs filled step by step; the page in the site build.
