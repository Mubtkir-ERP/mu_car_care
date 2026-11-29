# -*- coding: utf-8 -*-
# Copyright (c) 2026, Mubtkir and contributors
# For license information, please see license.txt

import frappe
from frappe import _
from frappe.model.document import Document


class CustomerVehicle(Document):
	def validate(self):
		self.clean_fields()
		self.set_customer_details()

	def clean_fields(self):
		if self.plate_number:
			self.plate_number = self.plate_number.strip().upper()
		if self.chassis_no:
			self.chassis_no = self.chassis_no.strip().upper()
		if self.vehicle_make:
			self.vehicle_make = self.vehicle_make.strip()
		if self.vehicle_model:
			self.vehicle_model = self.vehicle_model.strip()

	def set_customer_details(self):
		if self.customer:
			if not self.customer_name:
				self.customer_name = frappe.db.get_value("Customer", self.customer, "customer_name")
			if not self.contact_mobile:
				self.contact_mobile = frappe.db.get_value("Customer", self.customer, "mobile_no")
