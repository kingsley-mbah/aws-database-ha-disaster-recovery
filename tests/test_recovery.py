import json
from pathlib import Path
import unittest
from unittest.mock import Mock
from scripts.measure_recovery import measure, parse_time, read_ledger, read_recovered
from scripts.inspect_global import inspect

ROOT=Path(__file__).resolve().parents[1]


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.ledger=read_ledger(ROOT/"examples/acknowledged.csv")
        self.events=json.loads((ROOT/"examples/events.json").read_text())

    def test_fixture(self):
        result=measure(self.ledger, read_recovered(ROOT/"examples/recovered.csv"), self.events)
        self.assertEqual(result["observed_rto_seconds"],240)
        self.assertEqual(result["missing_acknowledged_count"],1)
        self.assertEqual(result["acknowledgment_gap_seconds"],10)

    def test_all_recovered(self):
        self.assertEqual(measure(self.ledger,[1,2,3,4],self.events)["acknowledgment_gap_seconds"],0)

    def test_hole(self):
        result=measure(self.ledger,[1,3,4],self.events)
        self.assertEqual(result["last_contiguous_recovered_id"],1)
        self.assertEqual(result["missing_acknowledged_count"],1)
        self.assertEqual(result["acknowledgment_gap_seconds"],30)

    def test_no_prefix(self):
        self.assertIsNone(measure(self.ledger,[3,4],self.events)["acknowledgment_gap_seconds"])

    def test_duplicate_and_timezone(self):
        with self.assertRaises(ValueError):
            measure(self.ledger,[1,1],self.events)
        with self.assertRaises(ValueError):
            parse_time("2026-01-01T12:00:00")

    def test_invalid_timing(self):
        with self.assertRaises(ValueError):
            measure(self.ledger,[1],dict(self.events,service_validated="2026-01-01T11:00:00Z"))

    def test_unexpected(self):
        self.assertEqual(measure(self.ledger,[1,2,3,4,5],self.events)["unexpected_marker_count"],1)


class TemplateTests(unittest.TestCase):
    def test_cloudformation_ha(self):
        r=json.loads((ROOT/"cloudformation/regional-ha.json").read_text())["Resources"]
        self.assertTrue(r["Cluster"]["Properties"]["StorageEncrypted"])
        self.assertEqual(r["Cluster"]["DeletionPolicy"],"Snapshot")
        self.assertFalse(r["Instance"]["Properties"]["PubliclyAccessible"])
        self.assertFalse(r["Reader"]["Properties"]["PubliclyAccessible"])
        self.assertNotEqual(r["Reader"]["Properties"]["AvailabilityZone"],r["Instance"]["Properties"]["AvailabilityZone"])

    def test_global_safeguards(self):
        code=(ROOT/"terraform/global/main.tf").read_text()
        member=(ROOT/"terraform/global/modules/member/main.tf").read_text()
        self.assertRegex(code,r"force_destroy\s*=\s*false")
        self.assertRegex(member,r"deletion_protection\s*=\s*true")
        self.assertRegex(member,r"count\s*=\s*2")
        self.assertIn("master_password_wo",member)
        self.assertNotIn("manage_master_user_password",member)

    def test_topology_readonly(self):
        client=Mock()
        client.describe_global_clusters.return_value={"GlobalClusters":[{"Status":"available","GlobalClusterMembers":[{"DBClusterArn":"arn:aws:rds:us-east-1:123456789012:cluster:fixture","IsWriter":True}]}]}
        regional=Mock()
        regional.describe_db_clusters.return_value={"DBClusters":[{"Status":"available","StorageEncrypted":True,"DBClusterMembers":[{},{}]}]}
        result=inspect(client,lambda r:regional,"fixture")
        self.assertEqual(result["members"][0]["instances"],2)
        regional.describe_db_clusters.assert_called_once_with(DBClusterIdentifier="fixture")


if __name__ == "__main__":
    unittest.main()
