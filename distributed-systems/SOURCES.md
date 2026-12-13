# Sources, attribution, and evidence

Research checked on 2026-12-13. This file records primary papers, books, official product documentation, and established operational material used to synthesize the skill. The skill paraphrases ideas and links to sources; it does not reproduce book chapters, figures, or substantial source text.

## Evidence classes

- **Formal result / academic model:** theorem or paper result under stated assumptions. It does not automatically describe a deployed product.
- **Algorithm paper:** protocol description and proof/evaluation under its model. Production implementation details may differ.
- **Official product contract:** documented behavior for a named product and version/configuration. Re-check current docs before depending on it.
- **Operational experience:** guidance or incident report from production practice; useful evidence, not a universal guarantee.
- **Textbook synthesis:** broad, attributed secondary treatment. Use original papers for theorem details.

## Skill format

| Source | Class and use | Rights / notes |
| --- | --- | --- |
| [Agent Skills specification](https://agentskills.io/specification) | Official format contract for a skill directory, required SKILL.md metadata, progressive references, and optional scripts/assets. | Consulted for compliance; no substantial specification text is reproduced. |

## Foundations and academic work

| Source | Class and use | Rights / notes |
| --- | --- | --- |
| Fischer, Lynch, Paterson, “Impossibility of Distributed Consensus with One Faulty Process,” JACM 32(2), 1985. [DOI](https://doi.org/10.1145/3149.214121) | Formal result: deterministic consensus termination in the asynchronous crash model. | ACM copyright; cite the result, do not copy paper text. |
| Gilbert and Lynch, “Brewer’s Conjecture and the Feasibility of Consistent, Available, Partition-Tolerant Web Services,” 2002. [MIT-hosted paper](https://groups.csail.mit.edu/tds/papers/Gilbert/Brewer6.pdf) | Formal CAP model and proof. | Academic paper; source terms apply. |
| Abadi, “Consistency Tradeoffs in Modern Distributed Database System Design,” IEEE Computer, 2012. [Author-hosted PDF](https://www.cs.umd.edu/~abadi/papers/abadi-pacelc.pdf) | PACELC as a design framing; explicitly distinguishes partition-time and normal-operation trade-offs. | IEEE copyright; concepts paraphrased. |
| Lamport, “Time, Clocks, and the Ordering of Events in a Distributed System,” 1978. [Author-hosted PDF](https://lamport.azurewebsites.net/pubs/time-clocks.pdf) | Happens-before, logical clocks, partial order. | ACM copyright; no source text reproduced. |
| Mattern, “Virtual Time and Global States of Distributed Systems,” 1989. [Author publication page](https://people.inf.ethz.ch/mattern/publ.html) | Vector timestamps, causal order, and consistent cuts. | Academic paper; concepts paraphrased. |
| Kulkarni et al., “Logical Physical Clocks and Consistent Snapshots in Globally Distributed Databases,” 2014. [University at Buffalo technical report](https://cse.buffalo.edu/tech-reports/2014-04.pdf) | Hybrid logical clocks and their causal/snapshot use. | Academic technical report; concepts paraphrased. |
| Lamport, “Paxos Made Simple,” 2001. [Author-hosted PDF](https://lamport.azurewebsites.net/pubs/paxos-simple.pdf) | Paxos safety and replicated state machines. | Author-hosted paper; source terms apply. |
| Ongaro and Ousterhout, “In Search of an Understandable Consensus Algorithm,” extended version, 2014. [Stanford PDF](https://web.stanford.edu/~ouster/cgi-bin/papers/raft-extended.pdf) | Raft election, log replication, safety, membership. | Paper is used as an algorithm source, not copied. |
| Lamport, Shostak, and Pease, “The Byzantine Generals Problem,” 1982. [Author-hosted PDF](https://lamport.azurewebsites.net/pubs/byz.pdf) | Byzantine fault model and agreement conditions. | ACM copyright; concepts paraphrased. |
| Chandra and Toueg, “Unreliable Failure Detectors for Reliable Distributed Systems,” JACM 43(2), 1996. [Author-hosted PDF](https://www.cs.utexas.edu/~lorenzo/corsi/cs380d/papers/ChandraToueg.pdf) | Failure detector assumptions and consensus liveness context. | ACM copyright; source terms apply. |
| Herlihy and Wing, “Linearizability: A Correctness Condition for Concurrent Objects,” TOPLAS 12(3), 1990. [Brown-hosted PDF](https://cs.brown.edu/~mph/HerlihyW90/p463-herlihy.pdf) | Linearizability definition and histories. | ACM copyright; definition paraphrased. |
| Shapiro et al., “A Comprehensive Study of Convergent and Commutative Replicated Data Types,” INRIA RR-7506, 2011. [Author-hosted PDF](https://asc.di.fct.unl.pt/~nmp/pubs/tr-inria-2011.pdf) | CRDT algebraic conditions and limits. | Research report; no text copied. |
| Blumofe and Leiserson, “Scheduling Multithreaded Computations by Work Stealing,” JACM 46(5), 1999. [Author-hosted PDF](https://www.cs.utexas.edu/~venkatar/sys_perf_analysis/ws_theory.pdf) | Work-stealing bounds for fully strict computations; not a guarantee for arbitrary distributed jobs. | ACM copyright; results summarized. |
| Corbett et al., “Spanner: Google’s Globally-Distributed Database,” OSDI 2012. [Google Research PDF](https://static.googleusercontent.com/media/research.google.com/zh-CN//archive/spanner-osdi2012.pdf) | TrueTime uncertainty intervals, commit-wait, production system assumptions. | USENIX paper; concepts summarized. |

## Books

| Source | Class and use | Rights / notes |
| --- | --- | --- |
| Martin Kleppmann and Chris Riccomini, *Designing Data-Intensive Applications*, 2nd edition, O’Reilly, 2026. [Publisher page](https://www.oreilly.com/library/view/designing-data-intensive/9781098119058/) | Textbook synthesis of storage, replication, transactions, streams, consistency, and distributed design. | Copyrighted book; no chapters or figures reproduced. |
| Maarten van Steen and Andrew S. Tanenbaum, *Distributed Systems*, 4th edition, 2023. [Authors’ book page](https://www.distributed-systems.net/index.php/books/ds4/) | Textbook synthesis of architectures, processes, communication, coordination, consistency, replication, and fault tolerance. | Authors’ site provides its own terms; cite and read there. |

## Operations and documented systems

| Source | Class and use | Rights / notes |
| --- | --- | --- |
| Google SRE Book, “Handling Overload,” “Addressing Cascading Failures,” “Testing for Reliability,” and “Distributed Consensus for Reliability.” [Book index](https://sre.google/sre-book/table-of-contents/) | Operational practices for overload, retries, dependency failures, testing, and recovery. | Google book content; concepts paraphrased. |
| AWS Builders’ Library, “Timeouts, retries, and backoff with jitter.” [Article](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/) | Production guidance on deadlines, retry amplification, jitter, and overload. | AWS article; paraphrased. |
| Jepsen, checker tutorial and Knossos. [Checker tutorial](https://github.com/jepsen-io/jepsen/blob/main/doc/tutorial/04-checker.md), [Knossos](https://github.com/jepsen-io/knossos) | History checking, models, and limits of finite concurrent testing. | Project source and licenses are linked in the repositories. |
| TLA+ Foundation / Leslie Lamport. [TLA+ home](https://lamport.azurewebsites.net/tla/tla.html), [high-level view](https://lamport.azurewebsites.net/tla/high-level-view.html) | TLA+, PlusCal, TLC, specification and model-checking concepts. | Use official tools and current documentation; no TLA+ tool is bundled. |
| PostgreSQL documentation, transaction isolation. [Current manual](https://www.postgresql.org/docs/current/transaction-iso.html) | Product-specific isolation semantics and serialization failures. | PostgreSQL docs are under PostgreSQL documentation terms; verify deployed major version. |
| Apache Kafka documentation, design and delivery semantics. [Design](https://kafka.apache.org/design/), [semantics](https://kafka.apache.org/documentation/#semantics) | Producer idempotence, transactions, offsets, and bounded exactly-once scope. | Apache Kafka project documentation; verify deployed version and client configuration. |
| RabbitMQ documentation, confirms, acknowledgements, prefetch. [Confirms](https://www.rabbitmq.com/docs/confirms), [prefetch](https://www.rabbitmq.com/docs/consumer-prefetch) | Acknowledgement and in-flight delivery contracts; duplicate processing and consumer bounds. | Product-specific; version/configuration matters. |
| NATS documentation, JetStream. [Concepts](https://docs.nats.io/concepts/jetstream), [publishing and deduplication](https://docs.nats.io/learn/jetstream/publishing) | Persistence, replay, ack tracking, duplicate windows. | Product-specific; message ID dedup is bounded by its configured tracking window. |
| etcd documentation, API guarantees. [v3.6 guarantees](https://etcd.io/docs/v3.6/learning/api_guarantees/), [locks](https://etcd.io/docs/v3.6/tasks/developer/how-to-create-locks/) | Revision, lease, lock, and consistency semantics. | Product-specific; verify API version and durability configuration. |
| Redis documentation, distributed locks. [Pattern](https://redis.io/docs/latest/develop/clients/patterns/distributed-locks/) | A product-described locking pattern; compare its assumptions with fencing analysis. | Product-specific; do not treat a lock recipe as proof for an external resource. |
| AWS Prescriptive Guidance, transactional outbox and saga patterns. [Outbox](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html), [saga](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/saga.html) | Operational pattern examples and limitations. | Vendor guidance; architecture is not bound to AWS services. |
| Chris Richardson, microservices.io, transactional outbox. [Pattern](https://microservices.io/patterns/data/transactional-outbox) | Problem framing, outbox mechanics, ordering and duplicate considerations. | Author's site and terms apply; concepts paraphrased. |
| Martin Kleppmann, “How to do distributed locking,” 2016. [Article](https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html) | Paused-owner failure and resource-enforced fencing tokens. | Author's article; attributed analysis, not a vendor contract. |

## Repository reuse and licensing

The repository's testing-and-quality skill already documents history testing, deterministic clocks, duplicate delivery, and outbox validation. Those ideas informed the testing workflow here; no sibling skill is required at runtime, and no substantial text or code was copied.

All scripts in this skill use the Python standard library and are newly authored for this directory. No third-party code, images, papers, book excerpts, or external assets are bundled. This directory does not declare a separate software/content license; cited works retain their own copyright and license terms. Check the cited source's current terms before redistributing any material.
