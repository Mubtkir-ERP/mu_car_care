// -*- coding: utf-8 -*-
// Copyright (c) 2026, Mubtkir and contributors
// For license information, please see license.txt

frappe.ui.form.on("Customer Vehicle", {
	setup: function (frm) {
		frm.set_query("customer", function () {
			return {
				filters: {
					disabled: 0,
				},
			};
		});
	},

	refresh: function (frm) {
		if (!frm.is_new()) {
			frm.add_custom_button(
				__("Create Vehicle Reception"),
				function () {
					frappe.new_doc("Vehicle Reception", {
						customer: frm.doc.customer,
						vehicle: frm.doc.name,
					});
				},
				__("Actions")
			);
		}
	},

	customer: function (frm) {
		if (frm.doc.customer) {
			frappe.db.get_value("Customer", frm.doc.customer, ["customer_name", "mobile_no"], function (r) {
				if (r) {
					frm.set_value("customer_name", r.customer_name || "");
					frm.set_value("contact_mobile", r.mobile_no || "");
				}
			});
		} else {
			frm.set_value("customer_name", "");
			frm.set_value("contact_mobile", "");
		}
	},
});
