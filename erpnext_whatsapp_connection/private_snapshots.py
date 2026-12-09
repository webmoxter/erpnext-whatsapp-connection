"""Store independent private snapshots without changing sender permissions."""

import frappe
from frappe import _
from frappe.utils import cint


class WhatsAppSnapshotFileMixin:
    def _delete_file_on_disk(self):
        if not (
            cint(self.is_private)
            and self.attached_to_doctype == "ERPNext WhatsApp Delivery History"
            and self.file_url
        ):
            return super()._delete_file_on_disk()

        # Equal PDF bytes can now occupy separate private URLs. Retain a blob
        # only when another File actually references that URL, not merely its hash.
        if not frappe.db.exists("File", {"file_url": self.file_url, "name": ["!=", self.name]}):
            self.delete_file_data_content()


def save_private_snapshot(filename, content, attached_to_doctype, attached_to_name):
    if not isinstance(content, (bytes, bytearray)) or not content.startswith(b"%PDF-"):
        frappe.throw(_("The private attachment is not a PDF document."))

    document = frappe.get_doc(
        {
            "doctype": "File",
            "file_name": filename,
            "content": bytes(content),
            "is_private": 1,
            "attached_to_doctype": attached_to_doctype,
            "attached_to_name": attached_to_name,
        }
    )
    native_save = document.save_file
    storage_name = f"wa-{frappe.generate_hash(length=32)}.pdf"

    def save_independent_file(*args, **kwargs):
        # Apply the native no-deduplication option only to this new File.
        # The normal insert, permission, attachment and rollback hooks still run.
        display_name = document.file_name
        document.file_name = storage_name
        try:
            kwargs["ignore_existing_file_check"] = True
            return native_save(*args, **kwargs)
        finally:
            document.file_name = display_name

    document.save_file = save_independent_file
    try:
        document.insert(ignore_permissions=True)
    finally:
        document.save_file = native_save
    return document

