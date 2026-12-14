# Consensus, replicated logs, and membership

Consensus lets a set of processes choose a value or agree on a sequence under a stated crash, network, and timing model. It is useful for small critical state such as membership, leader ownership, or a replicated command log. It adds quorum latency and loses progress when the required quorum is unavailable.

## Paxos and Raft

Paxos safety is built around monotonically increasing proposal numbers, promises, and accepting a value that preserves earlier choices. Multi-Paxos amortizes leadership establishment across log entries, but implementations still need leader recovery, durable acceptor state, log reconciliation, snapshots, and safe membership changes.

Raft decomposes consensus into leader election, log replication, and safety. Terms distinguish leadership epochs; a candidate needs a majority and an up-to-date log; committed entries are applied in log order. Persistent term/vote/log state and the exact commitment rules are correctness-critical. A heartbeat is not proof that a former leader has stopped.

Both algorithms can preserve safety despite arbitrary message delay, loss, duplication, and reordering when correctly implemented under their crash assumptions. Progress depends on eventual timely communication and a reachable quorum. Neither handles Byzantine behavior. Implementations add storage, RPC, batching, snapshot, and reconfiguration details that need their own validation.

## Elections, split brain, and membership

During a partition, each side may suspect the other. Only the side able to obtain a quorum may commit under majority consensus; the minority may serve stale reads only if the contract permits. A system that lets both sides accept uncoordinated writes has multi-leader conflict semantics, not a single Raft/Paxos leader.

Membership change changes which quorum intersects. Use the algorithm's reconfiguration protocol (for example, Raft joint consensus) rather than updating node lists independently. Review transitions where an old majority and new majority are disjoint, nodes restart with old metadata, or a failure occurs mid-change.

A leader lease is a timing-based optimization, not a substitute for term and quorum safety. Stale leaders must be unable to commit; downstream resources that are not part of the replicated log may still need fencing tokens.

## Review questions

- What exact persistent state survives restart?
- Which replica set and quorum rule apply at each membership transition?
- Can a timed-out client learn whether its command committed?
- How is a stale leader prevented from writing to a database or external API?
- What makes the liveness assumptions true in deployment: timeout ranges, network topology, disk latency, and operator procedures?

References: [Paxos Made Simple](https://lamport.azurewebsites.net/pubs/paxos-simple.pdf); [Raft extended paper](https://web.stanford.edu/~ouster/cgi-bin/papers/raft-extended.pdf); [FLP](https://doi.org/10.1145/3149.214121).
