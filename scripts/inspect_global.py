"""Read-only Aurora Global Database topology inspection using approved AWS credentials."""
import argparse
import json


def inspect(client, client_factory, global_id):
    response = client.describe_global_clusters(GlobalClusterIdentifier=global_id)
    clusters = response.get("GlobalClusters", [])
    if len(clusters) != 1:
        raise ValueError("Expected exactly one global cluster")
    cluster = clusters[0]
    members = []
    for m in cluster.get("GlobalClusterMembers", []):
        arn = m["DBClusterArn"]
        parts = arn.split(":")
        if len(parts) != 7 or parts[2] != "rds" or parts[5] != "cluster":
            raise ValueError("Unexpected cluster ARN")
        region, ident = parts[3], parts[6]
        regional = client_factory(region).describe_db_clusters(DBClusterIdentifier=ident)["DBClusters"][0]
        members.append({"region": region, "global_writer": m.get("IsWriter"),
                        "status": regional.get("Status"), "encrypted": regional.get("StorageEncrypted"),
                        "instances": len(regional.get("DBClusterMembers", []))})
    return {"status": cluster.get("Status"), "members": members,
            "note": "Topology only; this does not measure replication lag, connectivity, data loss or recoverability."}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--region", required=True)
    p.add_argument("--global-id", required=True)
    args = p.parse_args()
    try:
        import boto3
        from botocore.config import Config
        def factory(region):
            return boto3.client("rds", region_name=region,
                                config=Config(connect_timeout=5, read_timeout=15, retries={"max_attempts":3}))
        print(json.dumps(inspect(factory(args.region), factory, args.global_id), indent=2))
    except Exception as exc:
        print(f"Topology check incomplete ({type(exc).__name__}); review permissions and region")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
