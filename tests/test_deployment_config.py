import json
import unittest
from deployment_config import check_inventory, production_origin, required_inventory


class DeploymentConfigTests(unittest.TestCase):
    def evidence(self):
        return {"origin": "https://exchange.example", "deployment_id": "release-123",
                "build": ["VITE_SUPABASE_URL", "VITE_SUPABASE_PUBLISHABLE_KEY"],
                "runtime": ["SUPABASE_URL", "SUPABASE_PUBLISHABLE_KEY"]}

    def validate(self, evidence):
        return check_inventory(json.dumps(evidence), "https://exchange.example", "release-123")

    def test_complete_matching_release(self):
        self.assertTrue(self.validate(self.evidence()))

    def test_required_inventory_contains_names_only(self):
        self.assertEqual(required_inventory("https://exchange.example", "release-123"), self.evidence())

    def test_each_required_production_setting_is_mandatory(self):
        for scope, name in [("build", "VITE_SUPABASE_URL"), ("build", "VITE_SUPABASE_PUBLISHABLE_KEY"),
                            ("runtime", "SUPABASE_URL"), ("runtime", "SUPABASE_PUBLISHABLE_KEY")]:
            with self.subTest(name=name):
                evidence = self.evidence()
                evidence[scope].remove(name)
                with self.assertRaises(ValueError) as error:
                    self.validate(evidence)
                self.assertIn("Missing production settings:", str(error.exception))
                self.assertIn(name, str(error.exception))

    def test_all_missing_names_are_reported_together(self):
        evidence = self.evidence()
        evidence["runtime"] = []
        with self.assertRaises(ValueError) as error:
            self.validate(evidence)
        message = str(error.exception)
        self.assertIn("SUPABASE_URL", message)
        self.assertIn("SUPABASE_PUBLISHABLE_KEY", message)
        self.assertNotIn("VITE_SUPABASE_URL", message)

    def test_stale_or_wrong_host_inventory_cannot_pass(self):
        for key in ("origin", "deployment_id"):
            evidence = self.evidence()
            evidence[key] = "wrong"
            with self.assertRaises(ValueError):
                self.validate(evidence)

    def test_missing_evidence_cannot_pass(self):
        with self.assertRaises(ValueError):
            check_inventory("", "https://exchange.example", "release-123")
        with self.assertRaises(ValueError):
            check_inventory(json.dumps(self.evidence()), "https://exchange.example", "")

    def test_environment_values_are_rejected_and_not_reported(self):
        evidence = self.evidence()
        evidence["runtime"] = {"SUPABASE_PUBLISHABLE_KEY": "sensitive-example-value"}
        with self.assertRaises(ValueError) as error:
            self.validate(evidence)
        self.assertNotIn("sensitive-example-value", str(error.exception))

    def test_production_target_is_explicit_https_not_preview_or_local(self):
        for origin in ("", "http://exchange.example", "http://localhost:8080",
                       "https://id-preview--test.lovable.app", "https://user:password@exchange.example",
                       "https://exchange.example/auth", "https://exchange.example?token=private"):
            with self.subTest(origin=origin), self.assertRaises(ValueError):
                production_origin(origin)
        self.assertEqual(production_origin("https://exchange.example/"), "https://exchange.example")
        self.assertEqual(production_origin("http://localhost:8080", True), "http://localhost:8080")


if __name__ == "__main__":
    unittest.main()