# -*- coding: utf-8 -*-
# Copyright (c) 2026, Mubtkir and contributors
# For license information, please see license.txt

import frappe
from frappe import _


def execute(filters=None):
	filters = filters or {}
	columns = get_columns()
	data = get_data(filters)
	report_summary = get_report_summary(data)
	return columns, data, None, None, report_summary


def get_columns():
	return [
		{
			"fieldname": "name",
			"label": _("Order No"),
			"fieldtype": "Link",
			"options": "Vehicle Reception",
			"width": 165,
		},
		{
			"fieldname": "posting_date",
			"label": _("Order Date"),
			"fieldtype": "Date",
			"width": 110,
		},
		{
			"fieldname": "customer_name",
			"label": _("Customer Name"),
			"fieldtype": "Data",
			"width": 180,
		},
		{
			"fieldname": "vehicle_display",
			"label": _("Vehicle Type"),
			"fieldtype": "Data",
			"width": 160,
		},
		{
			"fieldname": "status",
			"label": _("Order Status"),
			"fieldtype": "Data",
			"width": 135,
		},
		{
			"fieldname": "selected_services",
			"label": _("Selected Services"),
			"fieldtype": "Data",
			"width": 220,
		},
		{
			"fieldname": "in_charge_name",
			"label": _("Responsible Employee"),
			"fieldtype": "Data",
			"width": 150,
		},
		{
			"fieldname": "billing_status",
			"label": _("Billing Status"),
			"fieldtype": "Data",
			"width": 120,
		},
		{
			"fieldname": "sales_invoice",
			"label": _("Sales Invoice"),
			"fieldtype": "Link",
			"options": "Sales Invoice",
			"width": 165,
		},
	]


def get_data(filters):
	conditions = ["docstatus < 2"]
	values = {}

	if filters.get("from_date"):
		conditions.append("posting_date >= %(from_date)s")
		values["from_date"] = filters.get("from_date")

	if filters.get("to_date"):
		conditions.append("posting_date <= %(to_date)s")
		values["to_date"] = filters.get("to_date")

	if filters.get("status"):
		conditions.append("status = %(status)s")
		values["status"] = filters.get("status")

	if filters.get("in_charge_name"):
		conditions.append("in_charge_name LIKE %(in_charge_name)s")
		values["in_charge_name"] = f"%{filters.get('in_charge_name')}%"

	if filters.get("billing_status") == "Billed":
		conditions.append("IFNULL(sales_invoice, '') != ''")
	elif filters.get("billing_status") == "Unbilled":
		conditions.append("IFNULL(sales_invoice, '') = ''")

	where_clause = " AND ".join(conditions)
	rows = frappe.db.sql(
		f"""
		SELECT
			name,
			posting_date,
			customer_name,
			vehicle_make,
			vehicle_model,
			status,
			service_window_film,
			service_ppf_protection,
			service_polishing,
			requested_services,
			in_charge_name,
			sales_invoice
		FROM `tabVehicle Reception`
		WHERE {where_clause}
		ORDER BY posting_date DESC, creation DESC
		""",
		values,
		as_dict=True,
	)

	for r in rows:
		make = (r.get("vehicle_make") or "").strip()
		model = (r.get("vehicle_model") or "").strip()
		r["vehicle_display"] = f"{make} - {model}" if (make and model) else (make or model or "-")

		services = []
		if r.get("service_window_film"):
			services.append(_("Window Film"))
		if r.get("service_ppf_protection"):
			services.append(_("PPF Protection"))
		if r.get("service_polishing"):
			services.append(_("Polishing"))
		if not services and r.get("requested_services"):
			services.append(r.get("requested_services"))
		r["selected_services"] = "، ".join(services) if services else "-"

		r["in_charge_name"] = r.get("in_charge_name") or "-"
		r["billing_status"] = "Billed" if r.get("sales_invoice") else "Unbilled"

	return rows


def get_report_summary(data):
	total = len(data)
	received = sum(1 for r in data if r.get("status") == "Received")
	in_progress = sum(1 for r in data if r.get("status") == "In Progress")
	completed = sum(1 for r in data if r.get("status") == "Work Completed")
	delivered = sum(1 for r in data if r.get("status") == "Delivered")
	billed = sum(1 for r in data if r.get("billing_status") == "Billed")
	unbilled = sum(1 for r in data if r.get("billing_status") == "Unbilled")

	return [
		{"value": total, "label": _("Total Orders"), "datatype": "Int", "indicator": "Blue"},
		{"value": received, "label": _("Received"), "datatype": "Int", "indicator": "Blue"},
		{"value": in_progress, "label": _("In Progress"), "datatype": "Int", "indicator": "Orange"},
		{"value": completed, "label": _("Work Completed"), "datatype": "Int", "indicator": "Green"},
		{"value": delivered, "label": _("Delivered"), "datatype": "Int", "indicator": "Grey"},
		{"value": billed, "label": _("Billed"), "datatype": "Int", "indicator": "Green"},
		{"value": unbilled, "label": _("Unbilled"), "datatype": "Int", "indicator": "Red"},
	]
