# Failover, switchover and failback

## Prerequisites

Approved disaster recovery exercise and change owner; validated backup restore; known healthy secondary with correct engine/versions; enough compute capacity and networking in recovery Region; KMS and secrets accessible; application deployment, routing, DNS/cache and pool reconnection procedures; independent acknowledged-write evidence; agreed RPO/RTO and stop criteria. Do not launch a failover from a public CI job.

## Local writer failure rehearsal

1. On a disposable HA cluster, confirm writer and eligible reader in different AZs. Start a controlled synthetic workload with independent acknowledgment log.
2. Record incident/test start, capture current writer and backup status. Manually trigger Aurora cluster failover via the RDS console only after authorized approval.
3. Observe RDS events and writer identity. Verify clients reconnect using the writer endpoint, check transaction outcomes, retry only idempotent or safely retryable operations. Do not assume IP addresses remain valid.
4. Validate application reads/writes, marker data, errors, latency and recovery timestamps. Record actual observed duration.

## Global Database planned switchover

- Use the managed **switchover** when all members are healthy and the engine/region/version combination supports it. Check replication, pending maintenance, regional application readiness and database network access.
- Drain writes and fence application writers, log last committed acknowledgment externally, select intended secondary in the RDS console. Review global cluster ID, target regional cluster and impact; an authorized owner explicitly approves.
- Managed switchover synchronizes before role transfer (designed for no data loss when prerequisites are met). Monitor topology and events. Confirm new writer, route traffic using approved endpoint/proxy/DNS configuration, refresh pools and enable writes only after validation.
- Validate the independent acknowledged-write ledger and business workflows; measure actual RTO. Stop if topology or validation is unclear.

## Regional outage / managed failover

- Determine whether outage is local or regional and choose the least disruptive appropriate recovery action. Do not execute planned switchover against an unavailable primary.
- Fence old writers using approved application/network controls where possible; avoid split-brain risks. Select a healthy secondary based on replication freshness and recovery readiness. Capture known lag and acknowledge possible recent data loss.
- Request explicitly approved managed **failover** to the chosen secondary. Service may require allowing data loss for unplanned failover. Never use that option as a default or from scripts/CI.
- Monitor new writer/secondary membership and errors. Validate read-only marker export against external acknowledgments before admitting writes when practical. Reconcile missing or ambiguous transactions; preserve evidence.
- Route application and integrations to the new primary; refresh connections. Validate critical workflows, actual recovery time and data loss; report unknowns and exceptions.

## Failback

Do not simply switch application traffic to the original Region. Verify it has rejoined or been rebuilt as a healthy secondary with compatible version and replicated data. Test networking and capacity, resolve any divergent histories, and perform a controlled managed switchover only after approval. Reconcile infrastructure-as-code state and region-role assumptions before any future Terraform apply; labels describe initial placement. Keep old data fenced until authorized retirement. Avoid detach/recreate while evidence is incomplete.

Official guidance: https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/aurora-global-database-disaster-recovery.html.
