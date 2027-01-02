# The board: state of each lesson

Words = script of the film, page, diagram, notes. Scenes = the pictures of the film. Check = a fresh checker looked at all of it. This file is made by `tools/board.py`.

**Ready of 158: words 22, scenes 22, check 21.** The voices and the films: `python3 tools/filmq.py status`.

| Lesson | Words | Scenes | Check | Open |
|---|---|---|---|---|
| **What data systems are for** | | | | |
| found-01 What a data system is: the record and its copies | ready | ready | ready | 4 to run later (notes) |
| found-02 Latency, percentiles and the tail | ready | ready | ready | 1 to run later (notes) |
| found-03 Faults, failures and the people who run systems | ready | ready | ready | 4 to run later (notes) |
| found-04 Describing load: the home timeline |  |  |  |  |
| found-05 Growing past one machine: shared-nothing, shared-disk and the cloud |  |  |  |  |
| found-06 Systems people can live with: operability, simplicity and change |  |  |  |  |
| **Computer networking** | | | | |
| net-01 What happens when you curl a URL | ready | ready | ready | 1 to run later (notes) |
| net-02 The link layer: Ethernet, MAC addresses and ARP |  |  |  |  |
| net-03 IP addresses, subnets and NAT |  |  |  |  |
| net-04 Routing, ICMP and traceroute |  |  |  |  |
| net-05 IPv6 for application engineers |  |  |  |  |
| net-06 UDP and the sockets API |  |  |  |  |
| net-07 TCP connections: handshake, states and TIME_WAIT |  |  |  |  |
| net-08 TCP performance: windows, congestion control and Nagle |  |  |  |  |
| net-09 DNS: how a name becomes an address |  |  |  |  |
| net-10 TLS 1.3, certificates and mTLS |  |  |  |  |
| net-11 HTTP/1.1, HTTP/2 and HTTP/3 over QUIC |  |  |  |  |
| net-12 Production networking: load balancers, timeouts, retries and pools | ready | ready | ready | 1 to run later (notes) |
| **Operating systems** | | | | |
| os-01 What a kernel does: system calls and user mode |  |  |  |  |
| os-02 Processes: fork, exec, wait and signals | ready | ready | ready | 1 to run later (notes) |
| os-03 Threads, and how the JVM maps them to the OS |  |  |  |  |
| os-04 CPU scheduling: EEVDF, nice and CPU quotas |  |  |  |  |
| os-05 Locks at the OS level: futexes and deadlock |  |  |  |  |
| os-06 Virtual memory: page tables, the TLB and page faults |  |  |  |  |
| os-07 Copy-on-write, mmap and the OOM killer | ready | ready | ready |  |
| os-08 Memory allocation: malloc, arenas and why RSS grows |  |  |  |  |
| os-09 The page cache, writeback and fsync |  |  |  |  |
| os-10 File systems: inodes, links and file descriptors |  |  |  |  |
| os-11 I/O models: blocking, epoll and io_uring |  |  |  |  |
| os-12 Containers are processes: namespaces and cgroups |  |  |  |  |
| **The relational model and SQL** | | | | |
| sql-01 The relational model, keys and NULL |  |  |  |  |
| sql-02 Designing a schema: normalization and constraints |  |  |  |  |
| sql-03 Joins, including semi and anti joins | ready | ready | ready | 1 to run later (notes) |
| sql-04 Aggregation: GROUP BY, FILTER, ROLLUP and GROUPING SETS |  |  |  |  |
| sql-05 Subqueries and common table expressions |  |  |  |  |
| sql-06 Window functions: ranking, LAG and running totals |  |  |  |  |
| sql-07 Window frames and gaps-and-islands |  |  |  |  |
| sql-08 LATERAL joins, top-N per group and keyset pagination | ready | ready | ready |  |
| sql-09 JSONB, upserts and MERGE | ready | ready | ready |  |
| sql-10 SQL from the JVM: JDBC, pools, batching and migrations |  |  |  |  |
| **Data models beyond tables** | | | | |
| model-01 Why other data models exist: Bigtable, Dynamo and the families |  |  |  |  |
| model-02 Model the access patterns first |  |  |  |  |
| model-03 Key-value stores and DynamoDB basics |  |  |  |  |
| model-04 DynamoDB single-table design and transactions |  |  |  |  |
| model-05 Wide-column stores with Cassandra |  |  |  |  |
| model-06 Document stores with MongoDB |  |  |  |  |
| model-07 Recursive CTEs: trees and graphs in SQL |  |  |  |  |
| model-08 Graph databases with Neo4j and Cypher |  |  |  |  |
| model-09 Triples, Datalog and GraphQL |  |  |  |  |
| **Storage engines and query execution** | | | | |
| store-01 Bytes, pages and durability: a log-structured store |  |  |  |  |
| store-02 Pages, tuples and heap files |  |  |  |  |
| store-03 The buffer pool |  |  |  |  |
| store-04 B+trees | ready | ready | ready | 1 to run later (notes) |
| store-05 LSM trees, SSTables and Bloom filters |  |  |  |  |
| store-06 Write-ahead logging and crash recovery |  |  |  |  |
| store-07 Indexes and reading EXPLAIN | ready | ready | ready | 1 to run later (notes) |
| store-08 Indexes for text, time and vectors |  |  |  |  |
| store-09 Query execution: iterators, joins and vectors |  |  |  |  |
| store-10 Query optimization and cardinality estimates |  |  |  |  |
| store-11 Column stores and compression |  |  |  |  |
| store-12 Materialized views and data cubes |  |  |  |  |
| store-13 Inside Neo4j: native graph storage, memory and clustering |  |  |  |  |
| store-14 Running PostgreSQL: processes, configuration, roles and connections |  |  |  |  |
| **Caching and in-memory data** | | | | |
| cache-01 Why caches work: latency, locality and hit ratios |  |  |  |  |
| cache-02 Inside an in-memory store: how Redis executes commands |  |  |  |  |
| cache-03 Core data types and their encodings |  |  |  |  |
| cache-04 Bitmaps, HyperLogLog, geo and the Redis 8 built-ins |  |  |  |  |
| cache-05 Expiry, eviction and memory |  |  |  |  |
| cache-06 Caching patterns and stampedes | ready | ready | ready | 1 to run later (notes) |
| cache-07 Keeping a cache honest: invalidation, leases and consistency |  |  |  |  |
| cache-08 Rate limiting and idempotency keys |  |  |  |  |
| cache-09 Persistence and replication |  |  |  |  |
| cache-10 Redis Cluster and production operations |  |  |  |  |
| **Encoding, APIs and workflows** | | | | |
| enc-01 From objects to bytes: JSON, binary formats and serializers |  |  |  |  |
| enc-02 Schemas that evolve: Protobuf, Avro and compatibility |  |  |  |  |
| enc-03 Data outlives code: rolling upgrades and migrations | ready | ready | ready | 1 to run later (notes) |
| enc-04 Calling other services: REST, RPC and gRPC |  |  |  |  |
| enc-05 Durable execution: workflows that survive crashes |  |  |  |  |
| **Replication** | | | | |
| repl-01 One leader, many followers: sync, async and failover |  |  |  |  |
| repl-02 Replication logs: statements, WAL and logical rows |  |  |  |  |
| repl-03 When followers lag: read-your-writes, monotonic reads and consistent prefix | ready | ready | ready | 2 to run later (notes) |
| repl-04 PostgreSQL replication, backups and failover | ready | ready | ready | 2 to run later (notes) |
| repl-05 Many leaders: geo-distribution and write conflicts |  |  |  |  |
| repl-06 Local-first software and sync engines |  |  |  |  |
| repl-07 Leaderless replication: quorums, hinted handoff and read repair |  |  |  |  |
| repl-08 Concurrent writes: last write wins, version vectors and CRDTs |  |  |  |  |
| **Partitioning** | | | | |
| shard-01 Splitting data: key ranges, hashes and tenants | ready | ready | ready | 3 to run later (notes) |
| shard-02 Partitioning: consistent hashing and hot keys |  |  |  |  |
| shard-03 Rebalancing and request routing |  |  |  |  |
| shard-04 Secondary indexes across shards: local and global |  |  |  |  |
| shard-05 Inside a Cassandra cluster: the token ring, gossip and failure detection |  |  |  |  |
| shard-06 Setting up and running a Cassandra cluster |  |  |  |  |
| shard-07 Running MongoDB: replica sets, sharding and the balancer |  |  |  |  |
| shard-08 DynamoDB under the hood: partitions, routers and capacity |  |  |  |  |
| shard-09 Inside a search cluster: OpenSearch nodes, shards and replicas |  |  |  |  |
| **Transactions** | | | | |
| txn-01 What a transaction promises: ACID and isolation levels | ready | ready | ready | 3 to run later (notes) |
| txn-02 Lost updates: row locks, SKIP LOCKED and job queues | ready | ready | ready | 5 to run later (notes) |
| txn-03 Write skew and phantoms: when there is no row to lock |  |  |  |  |
| txn-04 MVCC: versions, snapshots and VACUUM |  |  |  |  |
| txn-05 Concurrency control: locks, deadlocks and SSI |  |  |  |  |
| txn-06 Serial execution: Redis MULTI, WATCH and Lua |  |  |  |  |
| txn-07 Atomic commit across machines: two-phase commit and XA | ready | ready |  |  |
| txn-08 Transactions in NoSQL |  |  |  |  |
| **Faults, time and truth** | | | | |
| dist-01 Partial failure: networks that lose, delay and duplicate | ready | ready | ready | 4 to run later (notes) |
| dist-02 Detecting failure: timeouts, heartbeats and gray failure |  |  |  |  |
| dist-03 Clocks you can't trust: wall clocks, monotonic clocks and NTP |  |  |  |  |
| dist-04 Process pauses: when your own program stops the world |  |  |  |  |
| dist-05 Leases, locks and fencing tokens | ready | ready | ready | 5 to run later (notes) |
| dist-06 Ordering without a shared clock: logical clocks and IDs |  |  |  |  |
| dist-07 System models: crashes, lies, safety and liveness |  |  |  |  |
| dist-08 Testing distributed systems: Jepsen, TLA+ and simulation |  |  |  |  |
| **Consistency and consensus** | | | | |
| cons-01 Consistency models: what a read may return |  |  |  |  |
| cons-02 Linearizability: one copy, one timeline |  |  |  |  |
| cons-03 Total order broadcast and the many faces of consensus |  |  |  |  |
| cons-04 Consensus with Raft |  |  |  |  |
| cons-05 Coordination services: ZooKeeper, etcd and KRaft |  |  |  |  |
| cons-06 Distributed SQL: Spanner, CockroachDB and Aurora DSQL |  |  |  |  |
| **Messaging and logs** | | | | |
| msg-01 Queues and brokers: acknowledgements, redelivery and fan-out |  |  |  |  |
| msg-02 The log: Kafka's one big idea |  |  |  |  |
| msg-03 Partitions and segments on disk: retention and compaction |  |  |  |  |
| msg-04 The cluster: KRaft, replicas and the ISR |  |  |  |  |
| msg-05 Producers I: keys, partitions and ordering |  |  |  |  |
| msg-06 Producers II: batching, acks and idempotence |  |  |  |  |
| msg-07 Consumers: the poll loop, offsets and delivery guarantees |  |  |  |  |
| msg-08 Consumer groups and rebalancing |  |  |  |  |
| msg-09 Failure handling: poison pills, retries and dead letters |  |  |  |  |
| msg-10 Transactions and exactly-once |  |  |  |  |
| msg-11 Share groups and running Kafka in production |  |  |  |  |
| msg-12 A lighter log: Redis pub/sub and Streams |  |  |  |  |
| **Stream processing** | | | | |
| stream-01 Two systems, one truth: dual writes and change data capture |  |  |  |  |
| stream-02 Schemas, Connect and change data capture |  |  |  |  |
| stream-03 Event sourcing and CQRS: the log as the source of truth |  |  |  |  |
| stream-04 Time in streams: event time, windows and watermarks |  |  |  |  |
| stream-05 Kafka Streams: tables, state and windows |  |  |  |  |
| stream-06 Stream joins and complex event processing |  |  |  |  |
| stream-07 Fault tolerance in stream processing: checkpoints and exactly-once |  |  |  |  |
| stream-08 Streaming in Spark: Structured Streaming and watermarks |  |  |  |  |
| **Batch processing and analytics** | | | | |
| batch-01 Why big data systems exist, and when you don't need one |  |  |  |  |
| batch-02 Batch on one machine: pipes, sorting and hashing |  |  |  |  |
| batch-03 HDFS and MapReduce: the ideas that survived |  |  |  |  |
| batch-04 Hive: SQL on files, partitions and the metastore |  |  |  |  |
| batch-05 Columnar files: Parquet internals and pushdown |  |  |  |  |
| batch-06 The Spark execution model |  |  |  |  |
| batch-07 The shuffle, partitioning and joins |  |  |  |  |
| batch-08 The optimizer, AQE, skew and caching |  |  |  |  |
| batch-09 Spark 4 for JVM engineers: Connect, ANSI and VARIANT |  |  |  |  |
| batch-10 Warehouses and dimensional models: OLAP and star schemas |  |  |  |  |
| batch-11 Lakehouse tables with Apache Iceberg |  |  |  |  |
| batch-12 Row-level changes, compaction and catalogs |  |  |  |  |
| batch-13 Orchestrating batch work: DAGs, retries and backfills |  |  |  |  |
| batch-14 What batch output is for: ETL, ML features and serving data |  |  |  |  |
| batch-15 Choosing an engine: DuckDB, Spark, Trino and friends |  |  |  |  |
| **Derived data and doing right** | | | | |
| derive-01 Data integration: systems of record, lambda and kappa |  |  |  |  |
| derive-02 Unbundling the database: dataflow apps and streaming databases |  |  |  |  |
| derive-03 The end-to-end argument: idempotence from client to storage |  |  |  |  |
| derive-04 Constraints without coordination: timeliness and integrity |  |  |  |  |
| derive-05 Trust, but verify: audits, checksums and silent corruption |  |  |  |  |
| derive-06 Doing the right thing: bias, privacy, consent and the law |  |  |  |  |
