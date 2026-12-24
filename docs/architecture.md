# Availability and recovery design

| Failure | Intended protection | Residual risk |
| --- | --- | --- |
| Writer instance failure | Aurora reader in another AZ, regional writer endpoint | Connection interruption, in-flight transactions |
| AZ impairment | Distributed Aurora storage, provisioned compute in separate AZs | App and network may also be affected |
| Regional outage | Asynchronous Aurora Global Database secondary, preprovisioned compute | Recent acknowledged writes can be missing; application and DNS must recover |
| Accidental deletion/corruption | Automated backup/PITR, separately retained snapshots/copies | Restore time and choice of correct recovery time, replication may propagate bad writes |
| Engine upgrade | Eligible Blue/Green rehearsed switchover on a separate supported topology | Logical replication limits, application incompatibility, rollback divergence |

Illustrative design targets to agree with owners, **not measurements**: local incident RTO 5 min; planned regional switchover RPO 0 when supported and synchronized; unplanned regional RPO 60 sec, RTO 15 min; backup restore RPO/RTO based on tested recovery point and restore workload. Do not claim AWS guarantees these targets. RTO includes application and business recovery, not just time until RDS says available.

Review engine version/region compatibility, AZ subnet membership, network routing, DNS, security groups, KMS keys in each region, secrets distribution, monitoring/alerting, IAM roles, replication capacity, failover runbooks and restoration drills. The Terraform example uses four instances and a regional CloudFormation alternative uses two; these are billable. Primary compute and secondary compute placement names are initial topology, not fixed writer roles.

Monitor regional DB health and connections, CPU, memory, write latency, replication/global lag metrics applicable to engine/version, RDS events and business success rates. Missing CloudWatch samples are unknown, not zero. Verify regional RPO metric meaning and dimensions against current engine documentation. Aurora PostgreSQL can enforce a configured global RPO via rds.global_db_rpo where supported, with potential writer impact; test before enabling. Separate production data from public project evidence.
