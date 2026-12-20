# model-09 Triples, Datalog and GraphQL (format 2)

Generator: `brief/gen/model09.py`. Record: `content/lessons/model-09.json`. Old record: format 1, 4 sections, opening,
closing, flashcards, a stepper, an aside. No video.

## What changed

- 4 parts, 1,382 words of prose (341, 342, 341, 358). Same titles and order.
- Try box of part 1 is now a run: the triples in one PostgreSQL table, and the SPARQL query of the text as a self join
  (old box was a pen-and-paper exercise with no run). Part 3's box runs the given `ResolversTest` (old box was a
  prediction of a JSON answer that no server produced).
- The compare (Datalog vs recursive CTE) now has a run: the CTE returns C-1, C-2, C-7, C-9 on PostgreSQL 18.7, and a
  cycle stops at 11 facts. The Datalog side is marked as not run.
- Worked example: 4 steps (old step 5, the call count of nested `owners`, had no run: out). The SPARQL step says no
  engine ran.
- Deeper: the PostgreSQL error for a recursive reference in `NOT EXISTS` is now a measured output. Magic sets, the
  Stonebraker and Pavlo claim and DDIA chapter pointer are out (no source read now).
- New keys: `format`, `before` (model-08, model-07), `analogy`, `in_your_world`, `mistake`.
- Analogy: the clerk of a card index (kept from the old text). Why: a card with three boxes is a triple, reading only
  the new cards is the delta, one trip with all the numbers is the loader. No earlier course picture stands for a
  triple or a rule; the post office clerk stands for one queue, so it is not reused here.
- Lab: no code, test or solution change. Lab step 1 now says "2 of 17 passed, 15 failed" (measured). The old step 3
  sentence "against naive's 2.6 million" is out: the comment in `ReachabilityTest.kt` says naive gives "about 1.3
  million" on 200, the demo gives 2,626,999; the two count differently, and the text quotes only the demo.
- Minutes: 45, an estimate: 1,382 words (10.6), try boxes (13), lab 4 steps (12), quiz 5, drill 4.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Triples | One table of triples is also a graph | Compare | Q3: one set of facts in two views |
| 2 Datalog | Each round joins only the facts that the round before found, until a round finds none | Flow | Order matters: rounds 0 to 3 with 4, 3, 1, 0 new facts |
| 3 GraphQL | none | no_figure | The query, schema and answer are code; a drawing repeats them |
| 4 N+1 and batching | Field by field, 200 payments cost 401 calls; batched by level, 3 | Chart | Q1: numbers to compare (21, 101, 401, 3) |

`figshot.cjs model-09`: 0 problems; light and dark looked at.

## Measured on the test Mac (Apple M2 Max)

PostgreSQL 18.7 (`docker compose -p model-09 -f env/postgres.yml`, port 55719), fresh volume, then `down -v`.
Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-model-05/m09/`.

| Fact | Result |
|---|---|
| triple table self join for the SPARQL query | 1 row: ex:C-2, LU |
| CTE holders of M-0042 | C-1, C-2, C-7, C-9 |
| CTE with a cycle (C-2 owns C-1 added) | 11 facts, ends |
| CTE on a 199-link chain | 19,900 facts; 58.5, 52.4, 47.1 ms |
| recursive reference in NOT EXISTS | `ERROR: recursive reference to query "controls" must not appear within a subquery` |
| semi-naive rounds on 4 facts (Python script) | 4, 3, 1, 0 new; 8 facts |
| NaiveRoundsDemo | 50/1225/49/39,249; 100/4950/99/323,499; 200/19900/199/2,626,999; 400/79800/399/21,173,999 (same as old) |
| ResolverCallsDemo, 3 runs | 21 calls 54/55/54 ms; 101 calls 244/251/250 ms; 401 calls 1003/994/998 ms |
| ResolversTest alone (stubs) | 6 completed, 5 failed; naive test (100 calls) passed |
| Lab: solutionTest | 17 tests, 0 failures (Reachability 5, Resolvers 6, TripleStore 6) |
| Lab: test with stubs | 17 completed, 15 failed |

## Facts with a source and no run (read in this session)

| Fact | Source |
|---|---|
| RDF 1.2 Concepts: Candidate Recommendation Draft, 16 November 2026; triple term definition | w3.org/TR/rdf12-concepts |
| SPARQL 1.2 Query: Working Draft, 19 December 2026 | w3.org/TR/sparql12-query |
| `+` in a property path: one or more matches (read through a summary of the page, not a verbatim quote) | SPARQL 1.1 Query, property paths |
| GraphQL September 2025 edition: first since October 2021; OneOf input objects, schema coordinates | graphql.org blog |
| DataLoader coalesces loads of one frame of execution; per-request cache | DataLoader README |
| `@BatchMapping` loads children for a list of parents | Spring for GraphQL reference |
| QL semantics based on Datalog | CodeQL docs |
| Wikidata answers SPARQL | Wikidata SPARQL query service page |

Changed fact: the old text said RDF 1.2 became a Candidate Recommendation on 7 April 2026; the page read now is a
Candidate Recommendation Draft of 16 November 2026.

Dropped (no run, no source read now): Datalog "from 1980s research", Datomic and Nubank 2023, Soufflé 2.5 March 2025,
Google Mangle, schema.org JSON-LD share, Amazon Neptune SPARQL, Facebook released GraphQL in 2015, "about 2 ms a call
in a data centre", `@defer`/`@stream` still a proposal, Alex DeBrie's warning, graphql-java DataLoader, magic sets,
Stonebraker and Pavlo on RDF, "triple stores keep several sorted orders", servers cap query depth.

## Video

None.

## Not tested

No SPARQL engine, Datalog engine or GraphQL server ran. JSON-LD, Turtle parsing, batched timing (the lab counts calls,
not time).
