// -*- coding: utf-8 -*-
// Copyright (c) 2026, Mubtkir and contributors
// For license information, please see license.txt

frappe.query_reports["Due Maintenance Visits"] = {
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
			default: frappe.datetime.add_months(frappe.datetime.get_today(), 1),
		},
		{
			fieldname: "visit_status",
			label: __("Visit Status"),
			fieldtype: "Select",
			options: "\nScheduled\nCompleted\nCancelled\nNo Show",
			default: "Scheduled",
		},
	],

	formatter: function (value, row, column, data, default_formatter) {
		value = default_formatter(value, row, column, data);
		if (column.fieldname === "visit_status" && data && data.visit_status) {
			const style_map = {
				"Scheduled": data.is_overdue
					? { bg: "#fee2e2", color: "#b91c1c" }
					: { bg: "#fef3c7", color: "#b45309" },
				"Completed": { bg: "#dcfce7", color: "#15803d" },
				"Cancelled": { bg: "#f3f4f6", color: "#4b5563" },
				"No Show": { bg: "#f1f5f9", color: "#334155" },
			};
			const st = style_map[data.visit_status] || { bg: "#f3f4f6", color: "#374151" };
			const label = data.is_overdue ? `${__(data.visit_status)} (${__("Overdue")})` : __(data.visit_status);
			return `<span style="display:inline-block;padding:2px 10px;border-radius:999px;font-weight:700;background:${st.bg};color:${st.color};">${frappe.utils.escape_html(label)}</span>`;
		}
		return value;
	},
};
