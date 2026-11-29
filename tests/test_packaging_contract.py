"""Validate Bench dependency metadata without importing Frappe or ERPNext."""
import ast
import tomllib
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
V16_RANGE = ">=16.0.0,<17.0.0"


class PackagingContractTest(unittest.TestCase):
    def test_required_apps_are_declared_as_bench_dependencies(self):
        hooks = ROOT / "erpnext_whatsapp_connection" / "hooks.py"
        tree = ast.parse(hooks.read_text(encoding="utf-8"))
        declarations = [
            node.value
            for node in tree.body
            if isinstance(node, ast.Assign)
            and any(isinstance(target, ast.Name) and target.id == "required_apps"
                    for target in node.targets)
        ]
        self.assertEqual(len(declarations), 1, "hooks.py must declare required_apps once")
        required_apps = ast.literal_eval(declarations[0])
        self.assertIsInstance(required_apps, list)
        self.assertTrue(all(isinstance(app, str) and app for app in required_apps))
        self.assertIn("erpnext", required_apps)

        with (ROOT / "pyproject.toml").open("rb") as stream:
            project = tomllib.load(stream)
        dependencies = project["tool"]["bench"]["frappe-dependencies"]
        self.assertFalse(
            set(required_apps) - dependencies.keys(),
            f"Missing Bench declarations: {sorted(set(required_apps) - dependencies.keys())}",
        )
        for app in ("frappe", "erpnext"):
            with self.subTest(app=app):
                self.assertEqual(dependencies[app], V16_RANGE)


if __name__ == "__main__":
    unittest.main()
