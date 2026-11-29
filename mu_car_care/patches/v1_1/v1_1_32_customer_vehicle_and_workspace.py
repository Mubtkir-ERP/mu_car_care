# -*- coding: utf-8 -*-
# Copyright (c) 2026, Mubtkir and contributors
# For license information, please see license.txt

import frappe
from frappe.utils import nowdate


def execute():
	"""
	1. Reload Customer Vehicle and Vehicle Reception DocTypes.
	2. Reload Car Care Workspace.
	3. Ensure vehicle column on tabVehicle Reception and backfill existing vehicles.
	"""
	frappe.reload_doc("mu_car_care", "doctype", "customer_vehicle", force=True)
	frappe.reload_doc("mu_car_care", "doctype", "vehicle_reception", force=True)

	try:
		frappe.reload_doc("mu_car_care", "workspace", "car_care", force=True)
	except Exception:
		pass

	# Backfill existing vehicle receptions into Customer Vehicle
	try:
		receptions = frappe.db.sql(
			"""
			SELECT name, customer, customer_name, contact_mobile,
			       vehicle_make, vehicle_model, plate_number, vehicle_color, chassis_no, posting_date
			FROM `tabVehicle Reception`
			WHERE (vehicle IS NULL OR vehicle = '') AND (plate_number IS NOT NULL AND plate_number != '')
			""",
			as_dict=True,
		)
		for rec in receptions:
			plate = (rec.plate_number or "").strip().upper()
			if not plate:
				continue
			existing_veh = frappe.db.get_value("Customer Vehicle", {"plate_number": plate}, "name")
			if not existing_veh and rec.customer:
				try:
					doc = frappe.get_doc({
						"doctype": "Customer Vehicle",
						"customer": rec.customer,
						"customer_name": rec.customer_name,
						"contact_mobile": rec.contact_mobile,
						"registration_date": rec.posting_date or nowdate(),
						"vehicle_make": rec.vehicle_make or "Unknown",
						"vehicle_model": rec.vehicle_model or "",
						"plate_number": plate,
						"vehicle_color": rec.vehicle_color or "",
						"chassis_no": rec.chassis_no or "",
					})
					doc.flags.ignore_permissions = True
					doc.flags.ignore_mandatory = True
					doc.insert()
					existing_veh = doc.name
				except Exception:
					pass
			if existing_veh:
				frappe.db.set_value("Vehicle Reception", rec.name, "vehicle", existing_veh, update_modified=False)
	except Exception:
		pass

	frappe.clear_cache(doctype="Vehicle Reception")
	frappe.clear_cache(doctype="Customer Vehicle")
