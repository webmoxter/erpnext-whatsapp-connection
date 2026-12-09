import importlib.util
from pathlib import Path
import sys
from types import SimpleNamespace as NS
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
HISTORY = "ERPNext WhatsApp Delivery History"
PDF = b"%PDF-1.7\nsynthetic unchanged document bytes"


class PrivateSnapshotTests(unittest.TestCase):
    def setUp(self):
        self.rows = {}
        self.blobs = {}
        self.callbacks = []
        self.nonce = 0
        self.fail_insert = False
        self.documents = []
        self.fr = NS(session=NS(user="Administrator"), _=lambda value: value)
        self.fr.generate_hash = self.generate_hash
        self.fr.throw = lambda message: (_ for _ in ()).throw(ValueError(message))
        self.fr.db = NS(exists=self.exists)
        with patch.dict(sys.modules, {"frappe": self.fr, "frappe.utils": NS(cint=lambda x: int(x or 0))}):
            spec = importlib.util.spec_from_file_location(
                "snapshot_under_test", ROOT / "erpnext_whatsapp_connection/private_snapshots.py"
            )
            self.module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(self.module)
        fixture = self

        class NativeFile:
            def __init__(self, values):
                self.__dict__.update(values)
                self.name = f"file-{len(fixture.documents)}"
                self.owner = fixture.fr.session.user
                self.file_url = None
                self.delegated_cleanup = False
                fixture.documents.append(self)

            def save_file(self, *, content, ignore_existing_file_check=False):
                self.native_skip_dedup = ignore_existing_file_check
                if not ignore_existing_file_check:
                    match = next((row for row in fixture.rows.values() if row.content == content), None)
                    if match:
                        self.file_url = match.file_url
                        return
                self.file_url = "/private/files/" + self.file_name
                fixture.blobs[self.file_url] = content

            def insert(self, *, ignore_permissions=False):
                self.native_insert_called = True
                self.save_file(content=self.content)
                fixture.callbacks.append(self._delete_file_on_disk)
                if fixture.fail_insert:
                    raise ValueError("Synthetic later attachment validation failure")
                fixture.rows[self.name] = self
                return self

            def delete_file_data_content(self):
                fixture.blobs.pop(self.file_url, None)

            def _delete_file_on_disk(self):
                self.delegated_cleanup = True

        self.native = NativeFile
        extended = type("ExtendedFile", (self.module.WhatsAppSnapshotFileMixin, NativeFile), {})
        self.fr.get_doc = lambda values: extended(values)

    def generate_hash(self, *, length):
        self.nonce += 1
        return f"{self.nonce:0{length}x}"

    def exists(self, doctype, filters):
        self.assertEqual(doctype, "File")
        excluded = filters["name"][1]
        return any(row.name != excluded and row.file_url == filters["file_url"] for row in self.rows.values())

    def save(self, parent):
        return self.module.save_private_snapshot("invoice.pdf", PDF, HISTORY, parent)

    def test_identical_pdf_from_different_senders_has_independent_private_storage(self):
        first = self.save("first-history")
        self.fr.session.user = "sender@example.invalid"
        second = self.save("second-history")
        self.assertNotEqual(first.file_url, second.file_url)
        self.assertNotEqual(first.owner, second.owner)
        for row, parent in ((first, "first-history"), (second, "second-history")):
            self.assertEqual(self.blobs[row.file_url], PDF)
            self.assertEqual(row.file_name, "invoice.pdf")
            self.assertEqual(row.attached_to_name, parent)
            self.assertEqual(row.is_private, 1)
            self.assertTrue(row.native_insert_called)
            self.assertTrue(row.native_skip_dedup)
            self.assertIs(row.save_file.__func__, self.native.save_file)

    def test_rollback_cleans_new_url_without_deleting_identical_older_pdf(self):
        old = self.save("older-history")
        self.callbacks.clear()
        self.fr.session.user = "sender@example.invalid"
        new = self.save("new-history")
        del self.rows[new.name]
        for callback in self.callbacks:
            callback()
        self.assertNotIn(new.file_url, self.blobs)
        self.assertEqual(self.blobs[old.file_url], PDF)

    def test_validation_failure_retains_native_method_and_can_clean_uncommitted_blob(self):
        self.fail_insert = True
        with self.assertRaisesRegex(ValueError, "later attachment"):
            self.save("failed-history")
        row = self.documents[-1]
        self.assertIs(row.save_file.__func__, self.native.save_file)
        for callback in self.callbacks:
            callback()
        self.assertFalse(self.blobs)

    def test_shared_url_is_not_deleted_while_another_file_references_it(self):
        row = self.save("first-history")
        other = self.save("second-history")
        other.file_url = row.file_url
        row._delete_file_on_disk()
        self.assertIn(row.file_url, self.blobs)

    def test_non_whatsapp_file_uses_native_cleanup(self):
        row = self.save("history")
        row.attached_to_doctype = "Sales Invoice"
        row._delete_file_on_disk()
        self.assertTrue(row.delegated_cleanup)

    def test_invalid_content_creates_no_file_or_storage(self):
        for value in (b"not a PDF", "PDF text", None):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.module.save_private_snapshot("invoice.pdf", value, HISTORY, "history")
        self.assertFalse(self.documents)
        self.assertFalse(self.blobs)

