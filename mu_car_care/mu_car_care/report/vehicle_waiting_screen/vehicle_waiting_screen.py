# -*- coding: utf-8 -*-
# Copyright (c) 2026, Mubtkir and contributors
# For license information, please see license.txt

import frappe
from frappe import _


def execute(filters=None):
	filters = filters or {}
	columns = get_columns()
	data = get_data(filters)
	return columns, data


def get_columns():
	return [
		{
			"fieldname": "customer_name",
			"label": _("Customer Name"),
			"fieldtype": "Data",
			"width": 280,
		},
		{
			"fieldname": "vehicle_display",
			"label": _("Vehicle Type"),
			"fieldtype": "Data",
			"width": 280,
		},
		{
			"fieldname": "status",
			"label": _("Order Status"),
			"fieldtype": "Data",
			"width": 240,
		},
	]


def get_data(filters):
	conditions = ["docstatus = 1"]
	values = {}

	if filters.get("status"):
		conditions.append("status = %(status)s")
		values["status"] = filters.get("status")
	else:
		conditions.append("status IN ('Received', 'In Progress', 'Work Completed')")

	if filters.get("from_date"):
		conditions.append("posting_date >= %(from_date)s")
		values["from_date"] = filters.get("from_date")

	if filters.get("to_date"):
		conditions.append("posting_date <= %(to_date)s")
		values["to_date"] = filters.get("to_date")

	where_clause = " AND ".join(conditions)
	rows = frappe.db.sql(
		f"""
		SELECT
			customer_name,
			vehicle_make,
			vehicle_model,
			status
		FROM `tabVehicle Reception`
		WHERE {where_clause}
		ORDER BY
			FIELD(status, 'Work Completed', 'In Progress', 'Received', 'Delivered'),
			modified DESC
		""",
		values,
		as_dict=True,
	)

	for r in rows:
		make = (r.get("vehicle_make") or "").strip()
		model = (r.get("vehicle_model") or "").strip()
		r["vehicle_display"] = f"{make} - {model}" if (make and model) else (make or model or "-")

	return rows
