// -*- coding: utf-8 -*-
// Copyright (c) 2026, Mubtkir and contributors
// For license information, please see license.txt

frappe.query_reports["Vehicle Reception Summary"] = {
	filters: [
		{
			fieldname: "from_date",
			label: __("From Date"),
			fieldtype: "Date",
			default: frappe.datetime.month_start(),
		},
		{
			fieldname: "to_date",
			label: __("To Date"),
			fieldtype: "Date",
			default: frappe.datetime.get_today(),
		},
		{
			fieldname: "status",
			label: __("Order Status"),
			fieldtype: "Select",
			options: "\nDraft\nReceived\nIn Progress\nWork Completed\nDelivered\nCancelled",
		},
		{
			fieldname: "billing_status",
			label: __("Billing Status"),
			fieldtype: "Select",
			options: "\nBilled\nUnbilled",
		},
		{
			fieldname: "in_charge_name",
			label: __("Responsible Employee"),
			fieldtype: "Data",
		},
	],

	formatter: function (value, row, column, data, default_formatter) {
		value = default_formatter(value, row, column, data);
		if (column.fieldname === "status" && data && data.status) {
			const style_map = {
				"Received": { bg: "#dbeafe", color: "#1d4ed8" },
				"In Progress": { bg: "#fef3c7", color: "#b45309" },
				"Work Completed": { bg: "#dcfce7", color: "#15803d" },
				"Delivered": { bg: "#f1f5f9", color: "#334155" },
				"Draft": { bg: "#f3f4f6", color: "#4b5563" },
				"Cancelled": { bg: "#fee2e2", color: "#b91c1c" },
			};
			const st = style_map[data.status] || { bg: "#f3f4f6", color: "#374151" };
			return `<span style="display:inline-block;padding:2px 10px;border-radius:999px;font-weight:700;background:${st.bg};color:${st.color};">${frappe.utils.escape_html(__(data.status))}</span>`;
		}
		if (column.fieldname === "billing_status" && data && data.billing_status) {
			const is_billed = data.billing_status === "Billed";
			const bg = is_billed ? "#dcfce7" : "#fee2e2";
			const color = is_billed ? "#15803d" : "#b91c1c";
			return `<span style="display:inline-block;padding:2px 10px;border-radius:999px;font-weight:700;background:${bg};color:${color};">${frappe.utils.escape_html(__(data.billing_status))}</span>`;
		}
		return value;
	},
};
