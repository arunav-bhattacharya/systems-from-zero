# The concepts of the 157 stories

Made by a script from g01.json to g26.json. 890 concepts, and each one is new in exactly one lesson. A later lesson uses the same name as "known".

## Foundations

- `found-01` What a data system is: records, derived data and two kinds of work: record; key; durable; scan; index; cache; system of record; derived data; rebuild by replay
- `found-02` Latency, percentiles and the tail: request and response; response time; queue; utilization; percentile; histogram; load test; coordinated omission; tail latency amplification; hedged request
- `found-03` Faults, failures and the people who run systems: fault and failure; redundancy; single point of failure; timeout; retry; goodput; retry storm (metastable failure); exponential backoff and jitter; retry budget; blameless review
- `found-04` Describing load: the home timeline: load parameter; peak and average; followers and follows; home timeline; fan-out on read; fan-out on write; celebrity problem; hybrid with a threshold
- `found-05` Growing past one machine: shared-nothing, shared-disk and the cloud: core and worker; batch job; serial part; speed-up and Amdahl's law; coordination cost; scale up and scale out; cluster and node; shared-nothing and shared-disk; storage apart from compute; COST
- `found-06` Systems people can live with: operability, simplicity and change: metric; alert on a symptom, not on a cause; service level objective (SLO); error budget; burn rate; page and ticket; runbook

## Computer networking

- `net-01` What happens when you curl a URL: network name and IP address; packet; port; MAC address; header (encapsulation); router; round trip; connection (TCP); encryption (TLS); keep-alive
- `net-02` The link layer: Ethernet, MAC addresses and ARP: link (local network); switch; broadcast; ARP question; neighbour table; expiry of an entry (stale); gratuitous ARP; Destination Host Unreachable
- `net-03` IP addresses, subnets and NAT: bits of an address; network part and prefix length; same network or not; default gateway; private address; NAT; connection table (conntrack); idle timeout of the router
- `net-04` Routing, ICMP and traceroute: routing table and next hop; longest prefix wins; time to live (TTL); ICMP; traceroute; MTU; path MTU discovery
- `net-05` IPv6 for application engineers: IPv6 address; short form and one correct form; link-local and global address; address from the router and the own card (SLAAC); neighbour discovery; AAAA record; race of two addresses (Happy Eyeballs)
- `net-06` UDP and the sockets API: UDP datagram; socket; message boundaries; three places of loss; sequence number; acknowledgement (ACK); duplicate
- `net-07` TCP connections: handshake, states and TIME_WAIT: three-way handshake; listen and accept; four numbers name a connection; ephemeral port; refused, timeout, no route; close in two halves (FIN); CLOSE-WAIT; TIME-WAIT; connection pool
- `net-08` TCP performance: windows, congestion control and Nagle: latency and bandwidth; window (sliding window); bandwidth-delay product; flow control; congestion window; slow start; Nagle and the delayed receipt
- `net-09` DNS: how a name becomes an address: zone and delegation; resolver; authoritative server; DNS record; TTL of an answer; negative caching; copies in your own program
- `net-10` TLS 1.3, certificates and mTLS: what plain HTTP shows; secret key for both sides; key pair; digital signature; certificate; chain and trust store; TLS handshake; server name in the open (SNI); mutual TLS
- `net-11` HTTP/1.1, HTTP/2 and HTTP/3 over QUIC: HTTP request as text; one request at a time (HTTP/1.1); stream and frame (HTTP/2); head-of-line blocking; QUIC and HTTP/3; Alt-Svc
- `net-12` Production networking: load balancers, timeouts, retries and pools: load balancer; health check; balance connections or requests (L4 and L7); X-Forwarded-For; connect limit, answer limit, deadline; idempotent request; order of the idle times

## Operating systems

- `os-01` What a kernel does: system calls and user mode: kernel; user mode and kernel mode; system call; strace; trap; buffer; calls that need no kernel
- `os-02` Processes: fork, exec, wait and signals: process; parent and process number (PID); fork and exec; exit status and wait; zombie; signal; SIGTERM and SIGKILL; container (seen from outside); first process of a container (PID 1); shutdown hook
- `os-03` Threads, and how the JVM maps them to the OS: thread; stack of a thread; task of the kernel (TID); thread dump; task limit of a container; virtual thread; carrier
- `os-04` CPU scheduling: EEVDF, nice and CPU quotas: time slice and scheduler; running, ready, waiting; weight (nice); fair choice of the next task (EEVDF); CPU limit (quota and period); throttling
- `os-05` Locks at the OS level: futexes and deadlock: race condition; critical section; lock; compare-and-swap (CAS); futex; deadlock; lock order; wait-for graph
- `os-06` Virtual memory: page tables, the TLB and page faults: memory address; virtual and physical memory; page and frame; page table; page fault; reserved and used memory (VIRT and RES); TLB
- `os-07` Copy-on-write, mmap and the OOM killer: copy-on-write; file in memory (mmap); overcommit; memory limit of a container; OOM killer; two limits of a Java program
- `os-08` Memory allocation: malloc, arenas and why RSS grows: malloc and free; allocator with free lists; kept peak; arena; memory leak; memory outside the heap
- `os-09` The page cache, writeback and fsync: page cache; dirty page and writeback; fsync; group commit; save with a new name (rename)
- `os-10` File systems: inodes, links and file descriptors: inode; hard link and symbolic link; file descriptor; offset and append; deleted but open file; limit of open files; journal of a file system
- `os-11` I/O models: blocking, epoll and io_uring: blocking read; non-blocking read; busy waiting; epoll (ready list); event loop; requests in a shared ring (io_uring)
- `os-12` Containers are processes: namespaces and cgroups: one shared kernel; namespace; cgroup; layers of an image (overlay); filter for system calls (seccomp)

## The relational model and SQL

- `sql-01` The relational model, keys and NULL: database server and SQL; table, row, column; query (SELECT, WHERE); no order without ORDER BY; primary key; NULL and three answers; WHERE keeps only true
- `sql-02` Designing a schema: normalization and constraints: update anomaly; "X decides Y" (functional dependency); normalization; foreign key; constraint (NOT NULL, UNIQUE, CHECK); copy on purpose (denormalization); periods that must not overlap
- `sql-03` Joins, including semi and anti joins: join; one row for each pair; left join; condition in ON or in WHERE; EXISTS (semi join); NOT EXISTS (anti join); the trap of NOT IN
- `sql-04` Aggregation: GROUP BY, FILTER, ROLLUP and GROUPING SETS: aggregate (sum, count); GROUP BY; what may stand beside a group; HAVING; FILTER; ROLLUP (total lines); fan-out of a join
- `sql-05` Subqueries and common table expressions: subquery; three shapes of an answer; correlated subquery; query plan (EXPLAIN); WITH (named steps); inlined or stored step
- `sql-06` Window functions: ranking, LAG and running totals: window function (OVER); window for each shop (PARTITION BY); rank and ties; the row before (LAG); running total; filter one step later
- `sql-07` Window frames and gaps-and-islands: frame; ROWS and RANGE; a tie-breaker; last seven days, not seven rows; island (gaps and islands)
- `sql-08` LATERAL joins, top-N per group and keyset pagination: LIMIT and OFFSET; a list that moves; keyset (go on after the last row); index as a sorted list; top rows for each shop (LATERAL)
- `sql-09` JSONB, upserts and MERGE: document in a column (jsonb); index into documents (GIN); insert or do nothing (ON CONFLICT); upsert with a condition; MERGE
- `sql-10` SQL from the JVM: JDBC, pools, batching and migrations: JDBC and driver; cost of a database connection; right size of a pool; connection leak; batch. **Second film** "Three safe habits of a program": parameter in place of text (SQL injection); transaction (BEGIN, COMMIT); numbered migration

## Data models beyond tables

- `model-01` Why other data models exist: Bigtable, Dynamo and the families: three limits of a table; key-value store; document store; wide-column store with a sorted key; graph store; schema on read; range read
- `model-02` Model the access patterns first: partition key; sort key; access pattern; one table for each question; fit of question and key; put together or point to (embed or reference)
- `model-03` Key-value stores and DynamoDB basics: item and attribute; Query and Scan; filter after the read; capacity unit; conditional write; idempotency key as an own row
- `model-04` DynamoDB single-table design and transactions: items of one group under one key (item collection); single-table design; order of the sort key; second index (GSI); transaction of writes (TransactWriteItems)
- `model-05` Wide-column stores with Cassandra: partition in sorted files; a write only adds; merge of files (compaction); tombstone; queue in a table; claim with a check on many machines (LWT)
- `model-06` Document stores with MongoDB: document with a list inside; one write for one document is atomic; types and a rule for the collection (validator); aggregation pipeline; keys read and documents read (explain)
- `model-07` Recursive CTEs: trees and graphs in SQL: a table that points to itself; tree, parent, level; recursive query (WITH RECURSIVE); path of a row; cycle
- `model-08` Graph databases with Neo4j and Cypher: node and relationship; pattern as a drawing (MATCH); cost of a step; repeated step ({1,3}); busy node
- `model-09` Triples, Datalog and GraphQL: GraphQL query; resolver function; N+1 questions; collect and ask once (data loader); triple; rule for a walk (Datalog)

## Storage engines and query execution

- `store-01` Bytes, pages and durability: a log-structured store: append-only file; map in memory (keydir); length and check number of a record (CRC); torn tail; merge of dead records
- `store-02` Pages, tuples and heap files: page of a database; slot in a page; address of a row (page, slot); delete as a mark; vacuum; cost of one row; large value in its own place (TOAST)
- `store-03` The buffer pool: buffer pool; hit ratio; page in use (pin); who must leave (clock sweep); ring for a large scan; cold start and warm-up
- `store-04` B+trees: search by halves; page of signs (inner node); B+tree; leaf pages in a chain; page split; order of two columns in an index
- `store-05` LSM trees, SSTables and Bloom filters: random keys and sorted keys; table in memory (memtable); sorted file that never changes (SSTable); read the newest first; Bloom filter; levels of merged files; three costs: write, read, space
- `store-06` Write-ahead logging and crash recovery: two pages, one change; write-ahead log (WAL); position in the log (LSN); redo after a crash; checkpoint; half page and full copy (full-page write)
- `store-07` Indexes and reading EXPLAIN: read a plan from the bottom; four numbers of a step; equal columns first, then the range; index only scan (covering index); index for some rows (partial index); reasons to ignore an index; price of an index
- `store-08` Indexes for text, time and vectors: word index (inverted index); analyzer; meaning as a point (embedding); graph of near neighbours (HNSW)
- `store-09` Query execution: iterators, joins and vectors: step that gives one row (iterator); step that needs all rows (pipeline breaker); nested loop join; hash join; merge join; batch of rows
- `store-10` Query optimization and cardinality estimates: price of a plan (cost); statistics from a sample; guess for two conditions; guess beside the truth; statistics for columns that go together
- `store-11` Column stores and compression: operational work and analytical work; data warehouse; rows together or columns together; dictionary for a column; runs; few bits for small numbers (bit-packing); lowest and highest value of a part (zone map); order of the load
- `store-12` Materialized views and data cubes: stored answer (materialized view); refresh; change by change (incremental); change that needs the old rows; data cube
- `store-13` Inside Neo4j: native graph storage, memory and clustering: record with a fixed size; chain of links; two memories of a graph server; size of the graph in memory; majority of the servers (graph cluster)
- `store-14` Running PostgreSQL: processes, configuration, roles and connections: memory of one connection (work_mem); pooler before the database; reload or restart; first line that fits (pg_hba.conf); role with the smallest rights

## Caching and in-memory data

- `cache-01` Why caches work: latency, locality and hit ratios: ladder of memory; a few keys get most questions (locality); curve of misses and size; a copy can be old or gone
- `cache-02` Inside an in-memory store: how Redis executes commands: one command after the other; cost by the number of keys; SCAN in small pieces; text on the wire (RESP); many commands in one trip (pipeline)
- `cache-03` Core data types and their encodings: five types of values; ranking (sorted set); rank and equal points; small form and large form (listpack); cost of one key; large key
- `cache-04` Bitmaps, HyperLogLog, geo and the Redis 8 built-ins: numbers that you must not add; one bit for each person (bitmap); estimate from the longest row (HyperLogLog); merge of two counts; places as sorted numbers (geohash)
- `cache-05` Expiry, eviction and memory: end of a key (TTL); when an ended key leaves; full memory says no (noeviction); rules for what goes (eviction); cache apart from data
- `cache-06` Caching patterns and stampedes: ask the cache first (cache-aside); who loads and who writes (five patterns); stampede; one loads, the others wait (single-flight); ends at different times (jitter for a TTL); load again before the end
- `cache-07` Keeping a cache honest: invalidation, leases and consistency: delete the copy, do not write it; late reader (stale set); permission to fill (lease); version in the copy; follow the log of the database (CDC)
- `cache-08` Rate limiting and idempotency keys: counter with an end (fixed window); two steps in one (script); last 60 seconds (sliding window); cup of tokens (token bucket); answer stored with the key (idempotency key); owner and picture of the request
- `cache-09` Persistence and replication: picture of all keys (snapshot, RDB); picture beside the work; file of all commands (AOF); when the file goes to the disk (appendfsync); second server (replica of Redis); how many copies have it (WAIT)
- `cache-10` Redis Cluster and production operations: slot of a key; wrong server says where (MOVED); two keys in one slot (hash tag); one busy key on one server; busy key in many copies

## Encoding, APIs and workflows

- `enc-01` From objects to bytes: JSON, binary formats and serializers: from object to bytes (encoding); numbers in JSON; bytes that choose a class (Java serialization); JSON in fewer bytes (MessagePack, CBOR); same shape for both sides (schema)
- `enc-02` Schemas that evolve: Protobuf, Avro and compatibility: field with a number (Protobuf); old program reads new data (forward compatible); new program reads old data (backward compatible); reserved number; no names and no numbers (Avro); guard for each new form (schema registry)
- `enc-03` Data outlives code: rolling upgrades and migrations: two versions at the same time (rolling update); full record written back; feature flag; expand and contract; change only your field; old rows get the new value (backfill); line behind a waiting ALTER; one meaning for each name
- `enc-04` Calling other services: REST, RPC and gRPC: call to another computer (RPC); contract of an API; one connection for all calls (gRPC channel); client chooses the server (round robin in the client); deadline that travels; REST and gRPC
- `enc-05` Durable execution: workflows that survive crashes: progress outside the program (history); step that can fail (activity); play the code again (replay); same result each time (deterministic); step that takes back (saga); change the code while orders run (versioning)

## Replication

- `repl-01` One leader, many followers: sync, async and failover: one writer, many copies (leader and followers); when to say "saved" (sync and async); new copy from a picture and a position; change of the leader (failover); old leader stays out (fencing)
- `repl-02` Replication logs: statements, WAL and logical rows: send the command (statement log); send the bytes of the pages (physical log); send the rows (logical log); bookmark that keeps the log (replication slot); log that you write (trigger)
- `repl-03` When followers lag: read-your-writes, monotonic reads and consistent prefix: late copy (replication lag); see your own change (read your writes); never go back (monotonic reads); cause before effect (consistent prefix); position with each read (token)
- `repl-04` PostgreSQL replication, backups and failover: copy for a broken computer (standby); levels of "saved" (synchronous_commit); base backup and stored log; back to a point in time (PITR); test of the backup
- `repl-05` Many leaders: geo-distribution and write conflicts: two databases that accept changes (multi-leader); conflict of two changes; later time wins (last write wins); home for each row; keep both versions; change that overtakes
- `repl-06` Local-first software and sync engines: copy on the phone (local first); list of waiting changes (queue of mutations); server decides, phone repeats (rebase); moved position (operational transformation); letter with a name (text CRDT)
- `repl-07` Leaderless replication: quorums, hinted handoff and read repair: three equal copies (leaderless); groups that overlap (quorum, R + W > N); note for the absent one (hinted handoff); repair at the read (read repair); compare all in the background (anti-entropy)
- `repl-08` Concurrent writes: last write wins, version vectors and CRDTs: neither knew the other (concurrent); counter for each server (version vector); replaces or clashes; data that joins itself (CRDT); counter with one place for each server

## Partitioning

- `shard-01` Splitting data: key ranges, hashes and tenants: split the rows (shard); split by order (key range); split by hash; split by customer (tenant); large customer alone (cell)
- `shard-02` Partitioning: consistent hashing and hot keys: ring of hashes (consistent hashing); many places for each server (virtual nodes); copies on the next servers; cut the busy key; limit of one key
- `shard-03` Rebalancing and request routing: share that must move; fixed parts (partitions); part that splits when it grows; who knows the way (routing); move with a hand on it
- `shard-04` Secondary indexes across shards: local and global: question without the key (scatter and gather); index beside the data (local index); index for all (global index); index that is late
- `shard-05` Inside a Cassandra cluster: the token ring, gossip and failure detection: server that takes the question (coordinator); news from one to one (gossip); number of the start and of the news; how quiet is too quiet (phi); fill first, then answer (bootstrap)
- `shard-06` Setting up and running a Cassandra cluster: end of the mark (gc_grace); row that comes back (zombie); repair on a fixed day; rows left behind (cleanup); way out in order (drain, decommission)
- `shard-07` Running MongoDB: replica sets, sharding and the balancer: group with a vote (replica set); log of results (oplog); repeat inside the driver (retryable write). **Second film** "Even boxes, uneven work": good key for the split (shard key); balancer moves data, not work
- `shard-08` DynamoDB under the hood: partitions, routers and capacity: way of a write in DynamoDB; limit of one part; part that cuts itself; reason of the refusal; pay for each request, or for a fixed amount
- `shard-09` Inside a search cluster: OpenSearch nodes, shards and replicas: parts and copies of an index (primary and replica); size of a part; green, yellow, red; two rounds of a search (query, then fetch); price of page 1,000; not found at once (refresh)

## Transactions

- `txn-01` What a transaction promises: ACID and isolation levels: all or nothing (atomic); four promises (ACID); picture for each statement (Read Committed); one picture for all (Repeatable Read); as if one after the other (Serializable); repeat a refused package
- `txn-02` Lost updates: row locks, SKIP LOCKED and job queues: lost change (lost update); let the database calculate; lock at the read (FOR UPDATE); write only if nothing changed (version); take the next free job (SKIP LOCKED)
- `txn-03` Write skew and phantoms: when there is no row to lock: each one right, together wrong (write skew); lock the rows that you counted; row that is not there yet (phantom); row that is always there (parent row)
- `txn-04` MVCC: versions, snapshots and VACUUM: old and new version side by side (MVCC); number of the package (xmin, xmax); rule: which version do I see?; oldest reader (horizon); old versions in another place (undo log)
- `txn-05` Concurrency control: locks, deadlocks and SSI: kinds of locks that fit together; line at a lock; keep each lock to the end (two-phase locking); marks that stop nobody (SSI); limit for the wait (lock_timeout)
- `txn-06` Serial execution: Redis MULTI, WATCH and Lua: decision outside the store; packet with no decision (MULTI, EXEC); only if nobody touched it (WATCH)
- `txn-08` Transactions in NoSQL: wait, or be refused (conflict); refusal in DynamoDB; first writer wins (MongoDB); one partition in one step (Cassandra); data that needs no package

## Faults, time and truth

- `dist-01` Partial failure: networks that lose, delay and duplicate: no answer is a third result (partial failure); six places where it can stop; what TCP does not promise; cut in one direction; no limit is right
- `dist-02` Detecting failure: timeouts, heartbeats and gray failure: sign of life and its limit (heartbeat); false alarm or late alarm; ask a second one (SWIM); half fault (gray failure); two checks: alive and ready
- `dist-03` Clocks you can't trust: wall clocks, monotonic clocks and NTP: two clocks for two jobs (wall clock, monotonic clock); clocks run apart (drift) and get corrected (NTP); late clock loses the newer change; time with an error (interval); wait until the error is over (commit wait)
- `dist-04` Process pauses: when your own program stops the world: stop of the full program (pause); why a program stops; second check moves the gap; higher number for each holder (fencing token); measure your own pauses
- `dist-05` Leases, locks and fencing tokens: lock in Redis with an end; name in the lock; make it longer while you work (watchdog); lock for saving work, or for being right
- `dist-06` Ordering without a shared clock: logical clocks and IDs: cause and effect (happens before); counter that jumps (Lamport clock); time and counter together (hybrid clock); what the number does not say; id that sorts by time (UUIDv7, Snowflake)
- `dist-07` System models: crashes, lies, safety and liveness: list of allowed faults (system model); promise on the disk before the word; nothing bad, and something good at the end (safety, liveness); limit that may be wrong; one liar needs four (Byzantine fault)
- `dist-08` Testing distributed systems: Jepsen, TLA+ and simulation: order of events (schedule); world with a seed (deterministic simulation); rule after each step (invariant); check of the design (model checker); test from outside with faults (Jepsen)

## Consistency and consensus

- `cons-01` Consistency models: what a read may return: promise for reads (consistency model); as if there is one copy (linearizable); ladder of promises; answer or refuse (CAP); price on a quiet day (PACELC)
- `cons-02` Linearizability: one copy, one timeline: one moment for each step (linearization point); order that explains all (legal order); list with no order; groups that overlap are not enough
- `cons-03` Total order broadcast and the many faces of consensus: same list, same state (state machine); one list for all (total order broadcast); agree on one value (consensus); ask first, then propose (Paxos); no promise to be ready (FLP)
- `cons-04` Consensus with Raft: two leaders (split brain); term and random wait (Raft election); line that a majority has (commit); who may be the leader; lines that go away
- `cons-05` Coordination services: ZooKeeper, etcd and KRaft: small store that agrees (etcd, ZooKeeper); key that lives with its owner (session, lease key); message when something changes (watch); line of waiting ones; what if the small store is away
- `cons-06` Distributed SQL: Spanner, CockroachDB and Aurora DSQL: four layers of a distributed SQL database; distance in each write; one server gives the times (timestamp oracle); reader starts again (uncertainty); check at the end (optimistic commit)

## Messaging and logs

- `msg-01` Queues and brokers: acknowledgements, redelivery and fan-out: queue between two programs (broker); one message for many programs (exchange); "done" after the work (acknowledgement); how many at one time (prefetch); bad message aside (dead-letter queue)
- `msg-02` The log: Kafka's one big idea: log of messages (Kafka topic); number of a message (offset); bookmark of a reader (committed offset); group with a name (consumer group); time to keep (retention); lag
- `msg-03` Partitions and segments on disk: retention and compaction: parts of a topic (Kafka partition); files of a part (segment); when a file closes; keep the newest for each key (compaction); delete one key
- `msg-04` The cluster: KRaft, replicas and the ISR: copies of each part (replication factor); list of good copies (ISR); safe up to here (high watermark); smallest number of copies (min.insync.replicas); who names the new first one (KRaft)
- `msg-05` Producers I: keys, partitions and ordering: key decides the part (partitioner); order only inside one part; change of the number moves keys; choice of the key; message with no key
- `msg-06` Producers II: batching, acks and idempotence: list before the send (record accumulator); packet full or old (batch.size, linger.ms); answer comes later (callback, future); limit for all attempts (delivery timeout); no copy from a second attempt (idempotent producer)
- `msg-07` Consumers: the poll loop, offsets and delivery guarantees: take, work, bookmark (poll loop); place in memory and saved place (position, committed); maybe never (at-most-once); maybe two times (at-least-once); second time does no harm (idempotent consumer); bookmark that moves by itself (auto commit)
- `msg-08` Consumer groups and rebalancing: each part has one reader; share out again (rebalance); only what moves (cooperative rebalance); two clocks for one reader; save before you give it back; fixed name for a program (static member)
- `msg-09` Failure handling: poison pills, retries and dead letters: message that never works (poison pill); short fault or final fault; long wait in another topic (retry topic); later ones of the same account wait too
- `msg-10` Transactions and exactly-once: read, calculate, write (consume, transform, produce); package in Kafka (transaction); read only final ones (read committed); where the safety ends
- `msg-11` Share groups and running Kafka in production: many readers for one part (share group); lock for one message; done, back or refused (accept, release, reject); count of attempts; calculate the number of parts
- `msg-12` A lighter log: Redis pub/sub and Streams: call that nobody keeps (pub/sub); small log in Redis (stream); open list of a group (pending entries); take over from a dead worker (claim); how long is the log (trim)

## Stream processing

- `stream-01` Two systems, one truth: dual writes and change data capture: two writes from one program (dual write); two ways to go wrong; again is harmless
- `stream-02` Schemas, Connect and change data capture: table for messages (outbox); program that carries the messages (Debezium, Connect); message with its own form; who changes first; refuse at the door
- `stream-03` Event sourcing and CQRS: the log as the source of truth: store events, not states (event sourcing); calculate the state (fold); version of the list; view for a question (read model); picture on the way (snapshot of a list); old event in a new form (upcaster)
- `stream-04` Time in streams: event time, windows and watermarks: time of the event and time of reading; window; when is a window complete (watermark); late event; kinds of windows
- `stream-05` Kafka Streams: tables, state and windows: stream and table (KStream, KTable); table on the own disk (state store); log of the table (changelog); table ready on a second server (standby); sum counted two times
- `stream-06` Stream joins and complex event processing: join with a time limit (window join); join with the table of now; join with the table as it was (versioned table); wait before the join (grace); keys that never meet; pattern in a stream (CEP)
- `stream-07` Fault tolerance in stream processing: checkpoints and exactly-once: three things that must fit (place, state, output); one save for all (checkpoint of a job); marker in the stream (barrier); wait for the second marker (alignment); output after a restart
- `stream-08` Streaming in Spark: Structured Streaming and watermarks: small jobs, one after the other (micro-batch); memory of the open windows; what goes out (output mode)

## Batch processing and analytics

- `batch-01` Why big data systems exist, and when you don't need one: bytes that the question reads; speed of one machine; fixed price of a cluster; slowest task (straggler); work goes to the data
- `batch-02` Batch on one machine: pipes, sorting and hashing: small programs in one line (pipe); count with a map (hash aggregation); count with order (sort aggregation); sort in parts (external merge sort); number of different values
- `batch-03` HDFS and MapReduce: the ideas that survived: map, shuffle, reduce; add up before sending (combiner); what may be added in parts; blocks in three copies (HDFS); store apart from the machines (object storage)
- `batch-04` Hive: SQL on files, partitions and the metastore: files as a table (external table); one folder for each day (partition folder); skip folders (partition pruning); list of tables and folders (metastore); many tiny files
- `batch-05` Columnar files: Parquet internals and pushdown: last page of the file (Parquet footer); parts of a file (row group); filter that goes to the file (predicate pushdown); asked or really skipped
- `batch-06` The Spark execution model: plan now, work later (lazy); line that starts the work (action); one task for each piece; steps with no shuffle between (stage); list of steps for each piece (lineage)
- `batch-07` The shuffle, partitioning and joins: what a shuffle costs (shuffle files); copy the small side (broadcast join); number of parts after the shuffle; hint
- `batch-08` The optimizer, AQE, skew and caching: change the query before it runs (Catalyst); change the plan while it runs (AQE); see the giant part; keep a result (cache)
- `batch-09` Spark 4 for JVM engineers: Connect, ANSI and VARIANT: stop at a bad value (ANSI mode); try and keep the reason (try_cast); rows in, rows out
- `batch-10` Warehouses and dimensional models: OLAP and star schemas: long table of events (fact table); small tables around it (dimension, star schema); write over (type 1); new row with dates (type 2); own number for each row (surrogate key); one wide table
- `batch-11` Lakehouse tables with Apache Iceberg: table as a list of files (table format, Iceberg); state of the table (snapshot in Iceberg); change in one moment (commit of the pointer); read an old state (time travel); columns with a number
- `batch-12` Row-level changes, compaction and catalogs: copy the file with the change (copy-on-write); slip beside the file (merge-on-read); pack small files (compaction of a table); delete old states (expire snapshots); files that no list knows (orphan files)
- `batch-13` Orchestrating batch work: DAGs, retries and backfills: order of the tasks (DAG); replace, not add (idempotent task); day of the task (logical date); second copy of a slow task (speculative execution); repair old days (backfill of tasks)
- `batch-14` What batch output is for: ETL, ML features and serving data: learn from old cases (training data); future in the data (leakage); since when did we know it (time of writing); first load, then change (ELT); build beside, then switch
- `batch-15` Choosing an engine: DuckDB, Spark, Trino and friends: engine inside the program (DuckDB); cluster that is always ready (Trino); store that is made for one question (ClickHouse); what must be in memory at once; one table, many engines

## Derived data and doing right

- `derive-01` Data integration: systems of record, lambda and kappa: map of the copies; version two beside version one (Kappa); caught up; switch in steps with a way back; one code, not two (Lambda)
- `derive-02` Unbundling the database: dataflow apps and streaming databases: an index follows its table; last piece of the way (screen as a copy); ask again or send (poll and push); fill the gap
- `derive-03` The end-to-end argument: idempotence from client to storage: each guard has an end; check at the two ends (end-to-end argument); number from the first moment; how long to keep the numbers
- `derive-04` Constraints without coordination: timeliness and integrity: one place for one name (single decider); one written wish, many effects; late or wrong (timeliness, integrity); rule that may be checked later
- `derive-05` Trust, but verify: audits, checksums and silent corruption: compare line by line (reconciliation); number of a text (hash, SHA-256); tree of numbers (Merkle tree); chain of numbers (hash chain); number kept outside
- `derive-06` Doing the right thing: bias, privacy, consent and the law: way of a delete for each copy; throw the key away (crypto-shredding); collect less. **Second film** "Refused, and nobody knows why": measure the faults for each group; a person who can change it

## Parked: the place waits for the owner

- chunk of time (out of `store-08`). Suggestion: batch-04: there, each day has its own folder, and an old month goes away in one step. It is the same idea, first for a table of PostgreSQL.
- index of boxes (R-tree) (out of `store-08`). Suggestion: cache-04: there, Bruno looks for shops that are near. The boxes of PostGIS and the short codes of Redis answer the same question.
- own function is a black box (out of `batch-09`). Suggestion: batch-08: there, Spark changes the query before it runs. An own function is the place where it cannot look inside.
- send only the plan (Spark Connect) (out of `batch-09`). Suggestion: batch-06: there, the viewer learns who plans and who works. Spark Connect moves only the planner out of the program.
- free document with types (VARIANT) (out of `batch-09`). Suggestion: a short box on the page of batch-05, because VARIANT stores typed values inside a Parquet file.

## Boxes on a page, not in a film (the seven gaps, and one of found-03)

- `found-01` What is the folder "labs"?
- `found-02` How does a real service count?
- `found-03` How often does a disk break?
- `found-05` Serverless
- `found-05` Microservices
- `found-06` The same alarm with a real tool
- `net-03` What is a VPN?
- `net-10` Where does a private key live?
- `os-12` How is an image made?

## Core lessons (approved by the owner on 31 December 2026)

`found-01`, `found-02`, `found-03`, `net-01`, `net-12`, `os-02`, `os-07`, `sql-03`, `sql-08`, `sql-09`, `sql-10`, `store-04`, `store-07`, `cache-06`, `enc-03`, `repl-03`, `repl-04`, `shard-01`, `txn-01`, `txn-02`, `dist-01`, `dist-05`, `msg-01`, `stream-02`, `derive-03`

## Lessons that gain most by an interactive diagram (proposal)

`found-04`, `net-03`, `net-07`, `net-10`, `cache-05`, `cache-06`, `cache-07`, `cache-10`, `repl-01`, `shard-02`, `os-04`, `store-04`, `store-05`, `store-07`, `txn-03`, `txn-04`, `dist-05`, `cons-04`, `msg-05`, `stream-04`, `stream-07`, `batch-08`, `derive-03`
