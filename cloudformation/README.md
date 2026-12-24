# Standalone regional HA alternative

Separate Aurora cluster with two provisioned instances in distinct AZs. Use existing approved DB subnet group, scoped SGs and regional KMS key. RDS-managed master credentials are supported here, but not for Global Database or Blue/Green; use a separate compatible source for those features.

Create private parameters JSON for ClusterName, EngineVersion, SubnetGroupName, SecurityGroupIds, KmsKeyArn, InstanceClass, WriterAz, ReaderAz and ProtectDeletion. Validate then create a change set:
```bash
aws cloudformation validate-template --template-body file://cloudformation/regional-ha.json
aws cloudformation create-change-set --stack-name portfolio-regional-ha --change-set-name first-review --change-set-type CREATE --template-body file://cloudformation/regional-ha.json --parameters file://$HOME/ha-parameters.json
aws cloudformation wait change-set-create-complete --stack-name portfolio-regional-ha --change-set-name first-review
aws cloudformation describe-change-set --stack-name portfolio-regional-ha --change-set-name first-review
# Execute only the explicitly approved change-set ID in the intended account/region.
```
For existing stacks choose UPDATE; review replacements/deletions. Never manage the same cluster with both tools. Deletion/replacement snapshots and protection do not constitute a backup recovery plan.
