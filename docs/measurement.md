# Measure recovery, not just failover completion

Use a disposable cluster. Set up sql/01_markers.sql on the writer. Send sequential marker IDs (1, 2, 3...) with one transaction at a time; after each client receives commit success, record the marker_id and UTC acknowledgment timestamp in a durable external ledger **outside the failure domain**. Do not log unacknowledged attempts as successful commits. Unknown commit outcomes require separate reconciliation. Preserve marker IDs and timestamps in a protected location.

After the approved failover/restore and before enabling general application writes where practical, export recovered marker IDs with sql/02_export.sql. Populate events.json from real observed incident start and full validated business-service recovery times in UTC. These fixtures are illustrative only.

```bash
mkdir -p results
# Run psql with authorized private connection; write the recovered CSV from the recovery endpoint.
# In psql: \i sql/02_export.sql
python scripts/measure_recovery.py --ledger results/acknowledged.csv --recovered results/recovered.csv --events results/events.json
```

- RTO observation = validated service restoration time minus outage/test start. Do not use database available status alone.
- Report missing acknowledged markers, unexpected markers and the time gap between the last contiguous recovered acknowledgment and last acknowledged commit. If no acknowledged prefix is recovered, gap is unknown. If all are recovered, observed gap is zero for the recorded workload only. Holes are counted explicitly; a later recovered marker does not hide an earlier missing marker.
- That acknowledgment gap is an *observed screening proxy* for data loss window, not definitive RPO for every transaction; ledger completeness, client clock synchronization, marker cadence, ambiguous acknowledgments, and actual business records matter. Reconcile all affected business data before approval.
- Compare results with agreed RPO/RTO objectives and document real exceptions. Never invent improvements or treat fixture times as measurements.

Optional topology check: install approved boto3 and run `python scripts/inspect_global.py --region us-east-1 --global-id "$APPROVED_GLOBAL_ID"`. Requires read-only DescribeGlobalClusters/DescribeDBClusters permissions. It does not perform failover or inspect actual replication lag. Use approved CloudWatch monitoring separately.
