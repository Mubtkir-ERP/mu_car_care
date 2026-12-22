# -*- coding: utf-8 -*-
# Copyright (c) 2026, Mubtkir and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.utils import getdate, nowdate


def execute(filters=None):
	filters = filters or {}
	columns = get_columns()
	data = get_data(filters)
	report_summary = get_report_summary(data)
	return columns, data, None, None, report_summary


def get_columns():
	return [
		{
			"fieldname": "sales_invoice",
			"label": _("Sales Invoice"),
			"fieldtype": "Link",
			"options": "Sales Invoice",
			"width": 165,
		},
		{
			"fieldname": "visit_date",
			"label": _("Scheduled Visit Date"),
			"fieldtype": "Date",
			"width": 120,
		},
		{
			"fieldname": "visit_status",
			"label": _("Visit Status"),
			"fieldtype": "Data",
			"width": 125,
		},
		{
			"fieldname": "customer_name",
			"label": _("Customer Name"),
			"fieldtype": "Data",
			"width": 180,
		},
		{
			"fieldname": "contact_mobile",
			"label": _("Mobile No"),
			"fieldtype": "Data",
			"width": 135,
		},
		{
			"fieldname": "vehicle_display",
			"label": _("Vehicle Type"),
			"fieldtype": "Data",
			"width": 160,
		},
		{
			"fieldname": "plate_number",
			"label": _("Plate Number"),
			"fieldtype": "Data",
			"width": 115,
		},
		{
			"fieldname": "actual_visit_date",
			"label": _("Actual Visit Date"),
			"fieldtype": "Date",
			"width": 120,
		},
		{
			"fieldname": "notes",
			"label": _("Notes"),
			"fieldtype": "Data",
			"width": 190,
		},
	]


def get_data(filters):
	conditions = ["si.docstatus = 1", "vmi.parenttype = 'Sales Invoice'"]
	values = {}

	if filters.get("from_date"):
		conditions.append("vmi.visit_date >= %(from_date)s")
		values["from_date"] = filters.get("from_date")

	if filters.get("to_date"):
		conditions.append("vmi.visit_date <= %(to_date)s")
		values["to_date"] = filters.get("to_date")

	if filters.get("visit_status"):
		conditions.append("vmi.visit_status = %(visit_status)s")
		values["visit_status"] = filters.get("visit_status")

	where_clause = " AND ".join(conditions)
	rows = frappe.db.sql(
		f"""
		SELECT
			vmi.parent AS sales_invoice,
			vmi.visit_date,
			vmi.visit_status,
			vmi.actual_visit_date,
			vmi.notes,
			si.customer_name,
			si.contact_mobile,
			si.custom_vehicle_make,
			si.custom_vehicle_model,
			si.custom_plate_number AS plate_number
		FROM `tabVehicle Maintenance Schedule Item` vmi
		INNER JOIN `tabSales Invoice` si ON si.name = vmi.parent
		WHERE {where_clause}
		ORDER BY vmi.visit_date ASC
		""",
		values,
		as_dict=True,
	)

	today = getdate(nowdate())
	for r in rows:
		make = (r.get("custom_vehicle_make") or "").strip()
		model = (r.get("custom_vehicle_model") or "").strip()
		r["vehicle_display"] = f"{make} - {model}" if (make and model) else (make or model or "-")
		r["contact_mobile"] = r.get("contact_mobile") or "-"
		r["plate_number"] = r.get("plate_number") or "-"
		r["notes"] = r.get("notes") or ""
		r["is_overdue"] = bool(r.get("visit_status") == "Scheduled" and r.get("visit_date") and getdate(r.get("visit_date")) < today)

	return rows


def get_report_summary(data):
	total = len(data)
	scheduled = sum(1 for r in data if r.get("visit_status") == "Scheduled")
	overdue = sum(1 for r in data if r.get("is_overdue"))
	completed = sum(1 for r in data if r.get("visit_status") == "Completed")
	no_show = sum(1 for r in data if r.get("visit_status") == "No Show")

	return [
		{"value": total, "label": _("Total Visits"), "datatype": "Int", "indicator": "Blue"},
		{"value": scheduled, "label": _("Scheduled"), "datatype": "Int", "indicator": "Orange"},
		{"value": overdue, "label": _("Overdue"), "datatype": "Int", "indicator": "Red"},
		{"value": completed, "label": _("Completed"), "datatype": "Int", "indicator": "Green"},
		{"value": no_show, "label": _("No Show"), "datatype": "Int", "indicator": "Grey"},
	]
