# Backup, PITR and Blue/Green

## Restore rehearsal
1. Review automated backup retention, latest restorable timestamp, snapshot state, encryption and authorized access. Snapshot copy/backup isolation into an approved recovery region/account may be appropriate with correct KMS and organizational policies.
2. Simulate a bad change using synthetic markers in a disposable database. Capture a known good UTC point and transaction evidence.
3. Select point-in-time restore in the RDS console (or restore a known-good snapshot), targeting a **new** cluster ID with approved private networking, KMS configuration and matching engine settings.
4. Provision associated DB instances if the restore path requires them. Wait for cluster and compute readiness, verify roles, parameter/option settings, endpoint, data, constraints and application workflows. Never assume cluster status alone proves recoverability.
5. Record recovery-point timestamp, restored marker coverage, restore duration and application validation. Route traffic only after approved reconciliation. Retain source and recovery artifacts until signed off; cleanup disposable resources separately.

## Blue/Green deployment

Use a separate *eligible* Aurora PostgreSQL source topology. Verify the supported engine versions, replication mode, parameter settings, extensions, logical replication limitations, networking, and AWS feature restrictions. In particular do not assume an Aurora Global Database or RDS-managed master-password configuration is eligible. Review current AWS documentation before choosing the strategy.

- Provision the green environment using the supported service workflow and rehearse upgrade/schema/app behavior. Apply only supported changes and account for replication restrictions (including DDL, keys, sequence behavior and large objects as applicable).
- Check replication lag, database health, backups, application connection behavior and switchover guardrails. Freeze conflicting changes and get approval.
- Switch over only from the approved healthy state and check endpoint, driver, read/write consistency, errors and workload performance.
- If verification fails, stop promotion. Green may have received new writes; switching back to blue is not an automatic safe rollback. Fence and reconcile changes, or follow approved forward-fix/restore plan.

Reference: [Aurora Blue/Green deployments](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/blue-green-deployments.html).
