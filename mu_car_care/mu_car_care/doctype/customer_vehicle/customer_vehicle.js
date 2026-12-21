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

	is_new_customer: function (frm) {
		if (frm.doc.is_new_customer) {
			frm.set_value("customer", "");
			frm.set_value("customer_name", "");
			frm.set_value("contact_mobile", "");
			frm.set_value("customer_type", "Individual");
		}
	},

	customer: function (frm) {
		if (frm.doc.customer) {
			frappe.db.get_value(
				"Customer",
				frm.doc.customer,
				["customer_name", "mobile_no", "customer_group", "customer_type"],
				function (r) {
					if (r) {
						frm.set_value("customer_name", r.customer_name || "");
						frm.set_value("contact_mobile", r.mobile_no || "");
						if (r.customer_group) {
							frm.set_value("customer_group", r.customer_group);
						}
						if (r.customer_type) {
							frm.set_value("customer_type", r.customer_type);
						}
					}
				}
			);
		}
	},

	contact_mobile: function (frm) {
		if (frm.doc.contact_mobile) {
			let cleaned = String(frm.doc.contact_mobile).replace(/[\s\+\-\(\)]/g, "");
			if (cleaned.startsWith("00")) {
				cleaned = cleaned.substring(2);
			}
			if (cleaned !== frm.doc.contact_mobile) {
				frm.set_value("contact_mobile", cleaned);
			}
		}
	},
});
