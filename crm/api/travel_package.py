import frappe
from frappe import _


@frappe.whitelist()
def get_travel_packages(
    page_length=20,
    page_length_count=20,
    start=0,
    filters=None,
    order_by="modified desc",
    search=None,
):
    """Fetch travel packages from the Travel ERP module."""
    try:
        _filters = {}
        if filters:
            import json
            if isinstance(filters, str):
                filters = json.loads(filters)
            _filters = filters

        if search:
            _filters["package_name"] = ["like", f"%{search}%"]

        packages = frappe.get_all(
            "Travel Package",
            fields=[
                "name",
                "package_name",
                "package_type",
                "min_no_pax",
                "active",
                "hotel_rating",
                "duration_day",
                "duration_nights",
                "cost_per_person",
                "docstatus",
                "modified",
                "creation",
                "owner",
            ],
            filters=_filters,
            order_by=order_by,
            limit_start=start,
            limit_page_length=page_length,
        )

        total_count = frappe.db.count("Travel Package", _filters)

        for pkg in packages:
            pkg["status"] = (
                "Submitted" if pkg.get("docstatus") == 1
                else "Draft" if pkg.get("docstatus") == 0
                else "Cancelled"
            )

        return {
            "data": packages,
            "total_count": total_count,
            "row_count": len(packages),
        }
    except Exception as e:
        frappe.log_error(f"Error fetching travel packages: {e}")
        return {"data": [], "total_count": 0, "row_count": 0, "error": str(e)}


@frappe.whitelist()
def get_travel_package(name):
    """Get a single travel package with all child tables."""
    try:
        doc = frappe.get_doc("Travel Package", name)
        return doc.as_dict()
    except frappe.DoesNotExistError:
        frappe.throw(_("Travel Package {0} not found").format(name), frappe.DoesNotExistError)


@frappe.whitelist()
def create_travel_package(doc):
    """Create a new travel package."""
    import json
    if isinstance(doc, str):
        doc = json.loads(doc)

    new_doc = frappe.new_doc("Travel Package")
    new_doc.update(doc)
    new_doc.insert()
    return new_doc.as_dict()


@frappe.whitelist()
def update_travel_package(name, doc):
    """Update an existing travel package."""
    import json
    if isinstance(doc, str):
        doc = json.loads(doc)

    existing_doc = frappe.get_doc("Travel Package", name)
    existing_doc.update(doc)
    existing_doc.save()
    return existing_doc.as_dict()


@frappe.whitelist()
def delete_travel_package(name):
    """Delete a travel package."""
    frappe.delete_doc("Travel Package", name, ignore_permissions=False)
    return {"message": "Travel Package deleted successfully"}


@frappe.whitelist()
def get_package_types():
    """Get all package types for filter dropdown."""
    try:
        types = frappe.get_all("Package Type", fields=["name"], order_by="name asc")
        return [t.name for t in types]
    except Exception:
        return []
