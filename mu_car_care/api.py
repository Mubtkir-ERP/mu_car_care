# -*- coding: utf-8 -*-
# Copyright (c) 2026, Mubtkir and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.mapper import get_mapped_doc
from frappe.utils import add_months, cint, flt, getdate, nowdate


@frappe.whitelist()
def calculate_maintenance_schedule(start_date=None, duration_years=None, distribution_method=None, duration_months=None):
	"""
	Calculate maintenance schedule visit dates based on warranty duration in years and frequency.
	"""
	if not start_date:
		start_date = nowdate()

	start_date = getdate(start_date)

	if duration_years:
		total_months = cint(duration_years) * 12
	elif duration_months:
		total_months = cint(duration_months)
	else:
		total_months = 12

	if total_months <= 0:
		total_months = 12

	method = (distribution_method or "Annual").strip()

	step_map = {
		"Monthly": 1,
		"شهري": 1,
		"Quarterly": 3,
		"ربع سنوي": 3,
		"Semi-Annual": 6,
		"نصف سنوي": 6,
		"Annual": 12,
		"سنوي": 12,
	}

	step = step_map.get(method, 12)
	visits = []

	current_month_offset = step
	while current_month_offset <= total_months:
		visit_date = add_months(start_date, current_month_offset)

		visits.append({
			"visit_date": str(visit_date),
			"visit_status": "Scheduled",
			"notes": "",
		})
		current_month_offset += step

	return visits


@frappe.whitelist()
def get_item_warranty_details(item_code=None):
	"""
	Safely fetch warranty period and terms for a given Item without throwing
	'Field not permitted in query' errors.
	"""
	if not item_code:
		return {"warranty_period": 1, "terms": None}

	data = {
		"warranty_period": 1,
		"terms": None,
		"maintenance_frequency": "Annual",
	}

	try:
		# Check if custom fields exist on tabItem safely via SQL metadata
		item_cols = frappe.db.get_table_columns("Item")
		fields = []
		if "custom_warranty_period" in item_cols:
			fields.append("custom_warranty_period")
		if "custom_warranty_terms" in item_cols:
			fields.append("custom_warranty_terms")
		if "custom_maintenance_frequency" in item_cols:
			fields.append("custom_maintenance_frequency")

		if fields and frappe.db.exists("Item", item_code):
			res = frappe.db.get_value("Item", item_code, fields, as_dict=True)
			if res:
				if res.get("custom_warranty_period"):
					data["warranty_period"] = cint(res.get("custom_warranty_period"))
				if res.get("custom_warranty_terms"):
					data["terms"] = res.get("custom_warranty_terms")
				if res.get("custom_maintenance_frequency"):
					data["maintenance_frequency"] = res.get("custom_maintenance_frequency")
	except Exception:
		pass

	# If terms not set from item custom field, search for matching Terms and Conditions
	if not data["terms"]:
		try:
			item_name = frappe.db.get_value("Item", item_code, "item_name")
			for candidate in [item_code, item_name]:
				if candidate and frappe.db.exists("Terms and Conditions", candidate):
					data["terms"] = candidate
					break

			if not data["terms"]:
				# Match any Terms & Conditions with warranty / ضمان in title
				default_terms = frappe.db.get_value("Terms and Conditions", {"name": ["like", "%ضمان%"]}, "name")
				if default_terms:
					data["terms"] = default_terms
		except Exception:
			pass

	return data


@frappe.whitelist()
def record_maintenance_visit(doctype, docname, row_idx, actual_visit_date=None, odometer_km=None, technician=None, notes=None):
	"""
	Whitelisted API for Sales/Service staff to record a completed maintenance visit directly.
	Works on Submitted Sales Invoices & Sales Orders without triggering accounting/cost-center validations.
	"""
	try:
		if not frappe.has_permission(doctype, "read", doc=docname):
			frappe.throw(_("Not permitted to access {0} {1}").format(doctype, docname), frappe.PermissionError)

		doc = frappe.get_doc(doctype, docname)
		if not doc.get("custom_maintenance_schedule"):
			frappe.throw(_("No maintenance schedule found on {0}").format(docname))

		target_row = None
		row_idx = cint(row_idx)

		for row in doc.custom_maintenance_schedule:
			if row.idx == row_idx:
				target_row = row
				break

		if not target_row:
			frappe.throw(_("Selected maintenance visit row #{0} was not found.").format(row_idx))

		actual_date = actual_visit_date or nowdate()

		# Format notes if technician or odometer provided
		updated_notes = notes or target_row.notes or ""
		extra_info = []
		if technician:
			extra_info.append(f"الفني: {technician}")
		if odometer_km:
			extra_info.append(f"العداد: {odometer_km} كم")
		if extra_info:
			if updated_notes:
				updated_notes += " | " + " - ".join(extra_info)
			else:
				updated_notes = " - ".join(extra_info)

		# Update the child row in the database directly
		frappe.db.set_value(
			"Vehicle Maintenance Schedule Item",
			target_row.name,
			{
				"actual_visit_date": actual_date,
				"visit_status": "Completed",
				"notes": updated_notes,
			},
		)
		frappe.db.commit()

		# Add a timeline audit comment safely
		try:
			doc.add_comment(
				"Comment",
				_("Maintenance visit #{0} recorded as Completed on {1}. Technician: {2}, Odometer: {3} KM").format(
					row_idx,
					actual_date,
					technician or _("Not specified"),
					odometer_km or _("Not specified"),
				),
			)
		except Exception:
			pass

		return {
			"success": True,
			"message": _("Maintenance visit #{0} updated to Completed successfully.").format(row_idx),
		}

	except Exception as e:
		frappe.log_error(title=_("Error Recording Maintenance Visit"), message=frappe.get_traceback())
		frappe.throw(_("Failed to record maintenance visit: {0}").format(str(e)))


def _get_or_create_service_item(default_code, candidates, default_name_ar=None, default_name_en=None):
	"""
	Safely locate an existing service Item in ERPNext or create it if missing.
	Ensures item_code link validation in Sales Invoice/Order/Quotation never fails.
	"""
	# 1. Exact match by item code or item name
	for candidate in candidates:
		if candidate and frappe.db.exists("Item", candidate):
			return candidate
		existing = frappe.db.get_value("Item", {"item_name": candidate}, "name")
		if existing:
			return existing

	# 2. LIKE search on active sales items
	for candidate in candidates:
		if candidate and len(candidate) >= 3:
			matched = frappe.db.get_value(
				"Item",
				{"item_name": ["like", f"%{candidate}%"], "is_sales_item": 1},
				"name",
			)
			if matched:
				return matched
			matched_code = frappe.db.get_value(
				"Item",
				{"item_code": ["like", f"%{candidate}%"], "is_sales_item": 1},
				"name",
			)
			if matched_code:
				return matched_code

	# 3. Create standard non-stock service item
	item_code = default_code
	item_name = default_name_ar or default_name_en or default_code

	item_group = "Services"
	if not frappe.db.exists("Item Group", item_group):
		item_group = frappe.db.get_value("Item Group", {"is_group": 0}, "name") or "All Item Groups"

	stock_uom = "Nos"
	for uom_cand in ["خدمة", "Service", "حبة", "Unit", "Nos"]:
		if frappe.db.exists("UOM", uom_cand):
			stock_uom = uom_cand
			break

	try:
		new_item = frappe.get_doc({
			"doctype": "Item",
			"item_code": item_code,
			"item_name": item_name,
			"item_group": item_group,
			"is_stock_item": 0,
			"is_sales_item": 1,
			"stock_uom": stock_uom,
			"description": item_name,
		})
		new_item.flags.ignore_permissions = True
		new_item.flags.ignore_mandatory = True
		new_item.insert(ignore_permissions=True)
		return new_item.name
	except Exception:
		any_item = frappe.db.get_value("Item", {"is_sales_item": 1}, "name")
		return any_item or item_code


def _build_film_description(source):
	lines = []
	if source.get("window_film_items"):
		for row in source.get("window_film_items"):
			specs = []
			degree = row.get("shade_degree") if isinstance(row, dict) else getattr(row, "shade_degree", None)
			film_type = row.get("film_type") if isinstance(row, dict) else getattr(row, "film_type", None)
			notes = row.get("notes") if isinstance(row, dict) else getattr(row, "notes", None)
			loc = row.get("window_location") if isinstance(row, dict) else getattr(row, "window_location", None)
			if degree:
				specs.append(f"{_('Degree')}: {degree}")
			if film_type:
				specs.append(f"{_('Type')}: {film_type}")
			if notes:
				specs.append(str(notes))
			spec_str = f" [{ ' - '.join(specs) }]" if specs else ""
			loc_label = _(loc) if loc else ""
			lines.append(f"• {loc_label}{spec_str}")
	else:
		glass_items = [
			(source.get("film_front_window"), _("Front Window"), source.get("film_front_degree"), source.get("film_front_uom")),
			(source.get("film_back_window"), _("Back Window"), source.get("film_back_degree"), source.get("film_back_uom")),
			(source.get("film_triangle_window"), _("Triangle Window"), source.get("film_triangle_degree"), source.get("film_triangle_uom")),
			(source.get("film_rear_driver"), _("Behind Driver Window"), source.get("film_rear_driver_degree"), source.get("film_rear_driver_uom")),
			(source.get("film_rear_passenger"), _("Behind Passenger Window"), source.get("film_rear_passenger_degree"), source.get("film_rear_passenger_uom")),
			(source.get("film_sunroof"), _("Sunroof"), source.get("film_sunroof_degree"), source.get("film_sunroof_uom")),
			(source.get("film_panorama"), _("Panorama Roof"), source.get("film_panorama_degree"), source.get("film_panorama_uom")),
		]
		for is_sel, name, degree, uom in glass_items:
			if is_sel:
				specs = []
				if degree:
					specs.append(f"{_('Degree')}: {degree}")
				if uom:
					specs.append(f"{_('Type')}: {uom}")
				spec_str = f" [{ ' - '.join(specs) }]" if specs else ""
				lines.append(f"• {name}{spec_str}")

	if not lines:
		lines.append(f"• {_('Window Film')}")

	header = _("Window Film Service")
	return f"{header}:\n" + "\n".join(lines)


def _build_ppf_description(source):
	ppf_items = [
		(source.get("ppf_full_body"), _("Full Car Body")),
		(source.get("ppf_front_bumper"), _("Front Bumper")),
		(source.get("ppf_rear_bumper"), _("Rear Bumper")),
		(source.get("ppf_driver_door"), _("Driver Door")),
		(source.get("ppf_passenger_door"), _("Passenger Door")),
		(source.get("ppf_rear_driver_door"), _("Behind Driver Door")),
		(source.get("ppf_rear_passenger_door"), _("Behind Passenger Door")),
		(source.get("ppf_trunk_door"), _("Trunk Door")),
		(source.get("ppf_front_headlights"), _("Front Headlights")),
		(source.get("ppf_rear_lights"), _("Rear Tail Lights")),
		(source.get("ppf_hood"), _("Hood")),
		(source.get("ppf_fenders"), _("Fenders")),
		(source.get("ppf_mirrors"), _("Mirrors")),
		(source.get("ppf_grille"), _("Grille")),
		(source.get("ppf_front_window"), _("Front Windshield (PPF)")),
	]
	lines = [f"• {name}" for is_sel, name in ppf_items if is_sel]
	if not lines:
		lines.append(f"• {_('PPF Protection')}")

	header = _("PPF Protection Service")
	return f"{header}:\n" + "\n".join(lines)


def _build_polish_description(source):
	polish_items = [
		(source.get("polish_inside"), _("Interior Polishing")),
		(source.get("polish_outside"), _("Exterior Polishing")),
		(source.get("polish_wax_layer"), _("Wax Layer")),
		(source.get("polish_seats"), _("Seats")),
		(source.get("polish_headlights"), _("Headlights Polishing")),
		(source.get("polish_rims"), _("Rims")),
		(source.get("polish_scratch_removal"), _("Scratch Removal")),
		(source.get("polish_wax_coat"), _("Wax Coat")),
		(source.get("polish_nano_ceramic"), _("Nano Ceramic")),
	]
	lines = [f"• {name}" for is_sel, name in polish_items if is_sel]
	if source.get("nano_layers_count"):
		lines.append(f"• {_('Nano Layers Count')}: {source.nano_layers_count}")
	if not lines:
		lines.append(f"• {_('Polishing')}")

	header = _("Polishing & Ceramic Service")
	return f"{header}:\n" + "\n".join(lines)


def _populate_transaction_items(source, target):
	"""
	Populate items table on Sales Invoice / Order / Quotation from Vehicle Reception services and agreed price.
	"""
	services = []

	# 1. Window Film
	has_film = source.get("service_window_film") or source.get("window_film_items") or any([
		source.get("film_front_window"), source.get("film_back_window"),
		source.get("film_triangle_window"), source.get("film_rear_driver"),
		source.get("film_rear_passenger"), source.get("film_sunroof"),
		source.get("film_panorama")
	])
	if has_film:
		code = _get_or_create_service_item(
			"خدمة عازل حراري",
			["خدمة عازل حراري", "عازل حراري", "Window Film", "عازل حراري للسيارات", "تظليل"],
			default_name_ar="خدمة عازل حراري",
			default_name_en="Window Film Service"
		)
		services.append({
			"item_code": code,
			"description": _build_film_description(source),
		})

	# 2. PPF Protection
	has_ppf = source.get("service_ppf_protection") or any([
		source.get("ppf_full_body"), source.get("ppf_front_bumper"),
		source.get("ppf_rear_bumper"), source.get("ppf_driver_door"),
		source.get("ppf_passenger_door"), source.get("ppf_rear_driver_door"),
		source.get("ppf_rear_passenger_door"), source.get("ppf_trunk_door"),
		source.get("ppf_front_headlights"), source.get("ppf_rear_lights"),
		source.get("ppf_hood"), source.get("ppf_fenders"),
		source.get("ppf_mirrors"), source.get("ppf_grille"),
		source.get("ppf_front_window")
	])
	if has_ppf:
		code = _get_or_create_service_item(
			"خدمة حماية PPF",
			["خدمة حماية PPF", "حماية PPF", "خدمة حماية السيارات PPF", "PPF Protection", "حماية السيارات"],
			default_name_ar="خدمة حماية PPF",
			default_name_en="PPF Protection Service"
		)
		services.append({
			"item_code": code,
			"description": _build_ppf_description(source),
		})

	# 3. Polishing
	has_polish = source.get("service_polishing") or any([
		source.get("polish_inside"), source.get("polish_outside"),
		source.get("polish_wax_layer"), source.get("polish_seats"),
		source.get("polish_headlights"), source.get("polish_rims"),
		source.get("polish_scratch_removal"), source.get("polish_wax_coat"),
		source.get("polish_nano_ceramic")
	])
	if has_polish:
		code = _get_or_create_service_item(
			"خدمة تلميع وسيراميك",
			["خدمة تلميع وسيراميك", "تلميع وسيراميك", "Polishing & Ceramic", "تلميع", "نانو سيراميك"],
			default_name_ar="خدمة تلميع وسيراميك",
			default_name_en="Polishing & Ceramic Service"
		)
		services.append({
			"item_code": code,
			"description": _build_polish_description(source),
		})

	# 4. Fallback if no specific checkboxes but requested_services exist
	if not services and source.get("requested_services"):
		code = _get_or_create_service_item(
			"خدمات العناية بالسيارات",
			["خدمات العناية بالسيارات", "خدمة عامة", "General Service", "Car Care Service"],
			default_name_ar="خدمات العناية بالسيارات",
			default_name_en="Car Care Service"
		)
		services.append({
			"item_code": code,
			"description": source.get("requested_services") or _("Car Care Services"),
		})

	# If still empty, default to Window Film
	if not services:
		code = _get_or_create_service_item(
			"خدمة عازل حراري",
			["خدمة عازل حراري", "عازل حراري", "Window Film"],
			default_name_ar="خدمة عازل حراري",
			default_name_en="Window Film Service"
		)
		services.append({
			"item_code": code,
			"description": _("Window Film Service"),
		})

	for srv in services:
		item_code = srv["item_code"]
		item_name = frappe.db.get_value("Item", item_code, "item_name") or item_code
		stock_uom = frappe.db.get_value("Item", item_code, "stock_uom") or "Nos"

		item_row = target.append("items", {})
		item_row.item_code = item_code
		item_row.item_name = item_name
		item_row.description = srv["description"]
		item_row.qty = 1.0
		item_row.uom = stock_uom
		item_row.stock_uom = stock_uom
		item_row.conversion_factor = 1.0


def _populate_warranty_and_maintenance(source, target):
	"""Auto-populate warranty details and maintenance schedule from Item settings."""
	start_date = getdate(target.get("posting_date") or source.get("posting_date") or nowdate())
	max_years = 0
	chosen_freq = None

	if target.meta.has_field("custom_warranty_details"):
		target.set("custom_warranty_details", [])

	for row in target.get("items") or []:
		details = get_item_warranty_details(row.item_code)
		years = cint(details.get("warranty_period") or 1)
		freq = details.get("maintenance_frequency") or "Annual"
		if years > max_years:
			max_years = years
		if not chosen_freq and freq:
			chosen_freq = freq

		if target.meta.has_field("custom_warranty_details"):
			w_row = target.append("custom_warranty_details", {})
			w_row.service_type = row.item_code
			w_row.warranty_period = years
			w_row.start_date = start_date
			w_row.end_date = add_months(start_date, years * 12)
			if details.get("terms"):
				w_row.terms = details.get("terms")

	if max_years <= 0:
		max_years = 1
	if not chosen_freq:
		chosen_freq = "Annual"

	if target.meta.has_field("custom_maintenance_duration_years"):
		target.custom_maintenance_duration_years = max_years
	if target.meta.has_field("custom_distribution_method"):
		target.custom_distribution_method = chosen_freq
	if target.meta.has_field("custom_maintenance_schedule"):
		target.set("custom_maintenance_schedule", [])
		visits = calculate_maintenance_schedule(
			start_date=start_date,
			duration_years=max_years,
			distribution_method=chosen_freq,
		)
		for v in visits:
			target.append("custom_maintenance_schedule", v)


def _apply_item_standard_rates(target):
	"""Fallback to Item.standard_rate when no Price List rate was resolved."""
	for row in target.get("items") or []:
		if not flt(row.rate):
			std_rate = flt(frappe.db.get_value("Item", row.item_code, "standard_rate"))
			if std_rate:
				row.price_list_rate = std_rate
				row.rate = std_rate
				row.amount = flt(row.qty) * std_rate


@frappe.whitelist()
def make_sales_invoice_from_reception(source_name, target_doc=None):
	"""Create a Sales Invoice pre-filled with vehicle details and services from Vehicle Reception."""
	def set_missing_values(source, target):
		target.custom_has_maintenance_schedule = 1
		target.custom_maintenance_start_date = source.posting_date
		_populate_transaction_items(source, target)
		_populate_warranty_and_maintenance(source, target)

		# Enable POS payment table automatically if a POS Profile exists
		pos_profile = frappe.db.get_value("POS Profile", {"disabled": 0}, "name")
		if pos_profile:
			target.is_pos = 1
			target.pos_profile = pos_profile

		try:
			target.run_method("set_missing_values")
		except Exception:
			pass
		_apply_item_standard_rates(target)
		try:
			target.run_method("calculate_taxes_and_totals")
		except Exception:
			pass

	doclist = get_mapped_doc(
		"Vehicle Reception",
		source_name,
		{
			"Vehicle Reception": {
				"doctype": "Sales Invoice",
				"field_map": {
					"customer": "customer",
					"plate_number": "custom_plate_number",
					"vehicle_make": "custom_vehicle_make",
					"vehicle_model": "custom_vehicle_model",
					"vehicle_color": "custom_vehicle_color",
					"odometer_km": "custom_odometer_reading",
					"chassis_no": "custom_chassis_no",
					"name": "custom_vehicle_reception_ref",
				},
			}
		},
		target_doc,
		set_missing_values,
	)

	return doclist


@frappe.whitelist()
def make_sales_order_from_reception(source_name, target_doc=None):
	"""Create a Sales Order pre-filled with vehicle details and services from Vehicle Reception."""
	def set_missing_values(source, target):
		target.custom_has_maintenance_schedule = 1
		target.custom_maintenance_start_date = source.posting_date
		if not target.delivery_date:
			target.delivery_date = source.posting_date
		_populate_transaction_items(source, target)
		try:
			target.run_method("set_missing_values")
		except Exception:
			pass
		try:
			target.run_method("calculate_taxes_and_totals")
		except Exception:
			pass

	doclist = get_mapped_doc(
		"Vehicle Reception",
		source_name,
		{
			"Vehicle Reception": {
				"doctype": "Sales Order",
				"field_map": {
					"customer": "customer",
					"plate_number": "custom_plate_number",
					"vehicle_make": "custom_vehicle_make",
					"vehicle_model": "custom_vehicle_model",
					"vehicle_color": "custom_vehicle_color",
					"odometer_km": "custom_odometer_reading",
					"chassis_no": "custom_chassis_no",
					"name": "custom_vehicle_reception_ref",
				},
			}
		},
		target_doc,
		set_missing_values,
	)

	return doclist


@frappe.whitelist()
def make_quotation_from_reception(source_name, target_doc=None):
	"""Create a Quotation pre-filled with vehicle details and services from Vehicle Reception."""
	def set_missing_values(source, target):
		target.custom_has_maintenance_schedule = 1
		target.custom_maintenance_start_date = source.posting_date
		_populate_transaction_items(source, target)
		try:
			target.run_method("set_missing_values")
		except Exception:
			pass
		try:
			target.run_method("calculate_taxes_and_totals")
		except Exception:
			pass

	doclist = get_mapped_doc(
		"Vehicle Reception",
		source_name,
		{
			"Vehicle Reception": {
				"doctype": "Quotation",
				"field_map": {
					"customer": "party_name",
					"plate_number": "custom_plate_number",
					"vehicle_make": "custom_vehicle_make",
					"vehicle_model": "custom_vehicle_model",
					"vehicle_color": "custom_vehicle_color",
					"odometer_km": "custom_odometer_reading",
					"chassis_no": "custom_chassis_no",
					"name": "custom_vehicle_reception_ref",
				},
			}
		},
		target_doc,
		set_missing_values,
	)

	return doclist


def sync_transaction_warranty(doc, method=None):
	"""
	Hook called on before_save for Sales Invoice, Sales Order, Quotation:
	1. Auto-assign service_type in custom_warranty_details from doc.items if missing.
	2. Map legacy car fields to standard fields.
	"""
	# 1. Map legacy car fields
	if doc.get("custom_car_type") and not doc.get("custom_vehicle_make"):
		doc.custom_vehicle_make = doc.custom_car_type
	if doc.get("custom_car_plate") and not doc.get("custom_plate_number"):
		doc.custom_plate_number = doc.custom_car_plate
	if doc.get("custom_car_model") and not doc.get("custom_vehicle_model"):
		doc.custom_vehicle_model = doc.custom_car_model
	if doc.get("custom_car_color") and not doc.get("custom_vehicle_color"):
		doc.custom_vehicle_color = doc.custom_car_color

	# 2. Auto sync service_type in warranty details from items
	if doc.get("custom_warranty_details") and doc.get("items"):
		items = doc.get("items")
		for idx, w_row in enumerate(doc.custom_warranty_details):
			if not w_row.service_type and idx < len(items):
				it = items[idx]
				w_row.service_type = it.item_code or it.item_name
				if not w_row.terms or not w_row.warranty_period:
					details = get_item_warranty_details(it.item_code)
					if details.get("warranty_period") and not w_row.warranty_period:
						w_row.warranty_period = details["warranty_period"]
					if details.get("terms") and not w_row.terms:
						w_row.terms = details["terms"]
