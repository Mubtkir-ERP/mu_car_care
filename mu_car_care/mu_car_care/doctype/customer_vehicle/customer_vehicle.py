# -*- coding: utf-8 -*-
# Copyright (c) 2026, Mubtkir and contributors
# For license information, please see license.txt

import re
import frappe
from frappe import _
from frappe.model.document import Document


class CustomerVehicle(Document):
	def validate(self):
		self.clean_fields()
		self.get_or_create_customer()

	def clean_fields(self):
		if self.contact_mobile:
			# Remove +, dashes, spaces, and leading 00
			cleaned = re.sub(r"[\s\+\-\(\)]", "", str(self.contact_mobile))
			if cleaned.startswith("00"):
				cleaned = cleaned[2:]
			self.contact_mobile = cleaned

		if self.plate_number:
			self.plate_number = self.plate_number.strip().upper()
		if self.chassis_no:
			self.chassis_no = self.chassis_no.strip().upper()
		if self.vehicle_make:
			self.vehicle_make = self.vehicle_make.strip()
		if self.vehicle_model:
			self.vehicle_model = self.vehicle_model.strip()
		if self.customer_name:
			self.customer_name = self.customer_name.strip()

	def get_or_create_customer(self):
		"""Link an existing customer or automatically create a new Customer record in ERPNext."""
		if not self.customer_name and self.customer:
			self.customer_name = frappe.db.get_value("Customer", self.customer, "customer_name")

		if not self.customer_name:
			frappe.throw(_("Please enter Customer Name"))

		# If customer is already linked (and not explicitly creating a new one), sync missing values
		if not self.is_new_customer and self.customer and frappe.db.exists("Customer", self.customer):
			cust = frappe.db.get_value(
				"Customer",
				self.customer,
				["customer_name", "customer_group", "customer_type", "mobile_no"],
				as_dict=True,
			)
			if cust:
				if not self.customer_name:
					self.customer_name = cust.customer_name
				if not self.contact_mobile and cust.mobile_no:
					self.contact_mobile = cust.mobile_no
				if not self.customer_group and cust.customer_group:
					self.customer_group = cust.customer_group
				if not self.customer_type and cust.customer_type:
					self.customer_type = cust.customer_type
			return

		# 1. Search for existing customer by exact name
		existing = frappe.db.get_value("Customer", {"customer_name": self.customer_name.strip()}, "name")
		if not existing and self.contact_mobile:
			existing = frappe.db.get_value("Customer", {"mobile_no": self.contact_mobile.strip()}, "name")

		if existing:
			self.customer = existing
			self.is_new_customer = 0
			return

		# 2. Create new customer in ERPNext
		cust_group = self.customer_group or "All Customer Groups"
		if not frappe.db.exists("Customer Group", cust_group):
			cust_group = frappe.db.get_value("Customer Group", {"is_group": 0}, "name") or "All Customer Groups"

		territory = "All Territories"
		if not frappe.db.exists("Territory", territory):
			territory = frappe.db.get_value("Territory", {"is_group": 0}, "name") or "All Territories"

		try:
			new_cust = frappe.get_doc({
				"doctype": "Customer",
				"customer_name": self.customer_name.strip(),
				"customer_type": self.customer_type or "Individual",
				"customer_group": cust_group,
				"territory": territory,
				"mobile_no": (self.contact_mobile or "").strip(),
			})
			new_cust.flags.ignore_permissions = True
			new_cust.flags.ignore_mandatory = True
			new_cust.insert(ignore_permissions=True)
			self.customer = new_cust.name
			self.is_new_customer = 0
		except Exception as e:
			frappe.log_error(title=_("Error creating customer from vehicle"), message=frappe.get_traceback())
			pass
