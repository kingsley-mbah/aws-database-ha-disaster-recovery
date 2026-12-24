# AWS Database High Availability and Disaster Recovery

Personal reference project for Aurora PostgreSQL multi-AZ availability, Global Database regional recovery, backup/PITR, failover/failback, and measurable RPO/RTO. Includes Terraform, alternative CloudFormation regional HA, recovery markers, and Python tools. No production data, actual deployments, or measured recovery claims.

```mermaid
flowchart LR
  APP["Application / connection pool"] --> W
  subgraph East["Primary Region"]
    W["Aurora writer AZ 1"] --> R["Reader AZ 2"]
    W --> B["Backups / PITR"]
  end
  subgraph West["Secondary Region"]
    S["Aurora secondary"] --> RR["Readers"]
  end
  W -->|Asynchronous global replication| S
  W --> C["CloudWatch and RDS events"]
  S --> C
  E["Independent acknowledged-write ledger"] -. "Recovery validation" .-> S
```

Use the writer endpoint for writes, provision a reader in another AZ, and test reconnect/retry behavior. Regional switchover and unplanned failover differ: an outage can cause lost acknowledged writes. Backups and PITR are independent protection layers and restore to separate clusters.

Global Database cannot use RDS-managed master passwords. The global Terraform example therefore uses Terraform 1.11+ ephemeral credentials and the AWS provider write-only password field. The independent CloudFormation regional stack uses managed master credentials, and is not a global or Blue/Green source stack.

## Local offline tests
```bash
python -m unittest discover -s tests -v
python scripts/measure_recovery.py --ledger examples/acknowledged.csv --recovered examples/recovered.csv --events examples/events.json
```

| Path | Purpose |
| --- | --- |
| terraform/global/ | Two regional clusters and instances; reusable member module |
| cloudformation/ | Alternative standalone regional HA stack |
| docs/ | Architecture, failover, backup/PITR, Blue/Green and measurement runbooks |
| sql/ | Manual synthetic marker setup and recovery extract |
| scripts/ | Recovery measurement and read-only global topology inspection |
| examples/ | Synthetic recovery fixture |
| tests/ | Offline tests |
| .github/workflows/ | Offline CI and Terraform validation only |

Ten offline unit tests passed locally, and the synthetic measurement fixture ran successfully. Terraform provider validation, CloudFormation deployment, SQL marker execution and live recovery exercises remain unverified.

Read the [architecture](docs/architecture.md) and [Terraform deployment instructions](terraform/global/README.md). Cloud resources incur charges; all deployment/failover actions are manual. No automated cloud mutation in CI.

References: [Aurora global DR](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-global-database-disaster-recovery.html), [Secrets Manager restrictions](https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/rds-secrets-manager.html), [Terraform RDS cluster](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/rds_cluster), [write-only arguments](https://developer.hashicorp.com/terraform/language/resources/ephemeral/write-only).
