// -*- coding: utf-8 -*-
// Copyright (c) 2026, Mubtkir and contributors
// For license information, please see license.txt

frappe.query_reports["Vehicle Waiting Screen"] = {
	filters: [
		{
			fieldname: "status",
			label: __("Order Status"),
			fieldtype: "Select",
			options: "\nReceived\nIn Progress\nWork Completed\nDelivered",
		},
		{
			fieldname: "from_date",
			label: __("From Date"),
			fieldtype: "Date",
		},
		{
			fieldname: "to_date",
			label: __("To Date"),
			fieldtype: "Date",
		},
		{
			fieldname: "auto_refresh",
			label: __("Auto Refresh (30s)"),
			fieldtype: "Check",
			default: 1,
		},
	],

	onload: function (report) {
		report.page.add_inner_button(__("TV Display Mode"), function () {
			$("body").toggleClass("mu-tv-mode");
			if ($("body").hasClass("mu-tv-mode")) {
				if (!document.getElementById("mu-tv-style")) {
					$("head").append(`
						<style id="mu-tv-style">
							body.mu-tv-mode .layout-side-section,
							body.mu-tv-mode .page-form,
							body.mu-tv-mode .navbar { display: none !important; }
							body.mu-tv-mode .layout-main-section { width: 100% !important; max-width: 100% !important; }
							body.mu-tv-mode .dt-cell__content { font-size: 20px !important; font-weight: 700 !important; padding: 12px 14px !important; }
							body.mu-tv-mode .dt-row { height: 58px !important; }
						</style>
					`);
				}
				if (document.documentElement.requestFullscreen) {
					document.documentElement.requestFullscreen().catch(() => {});
				}
			} else if (document.fullscreenElement && document.exitFullscreen) {
				document.exitFullscreen().catch(() => {});
			}
		});

		if (report._mu_refresh_timer) {
			clearInterval(report._mu_refresh_timer);
		}
		report._mu_refresh_timer = setInterval(function () {
			const auto_refresh = report.get_filter_value("auto_refresh");
			if (auto_refresh && frappe.get_route()[1] === "Vehicle Waiting Screen") {
				report.refresh();
			}
		}, 30000);
	},

	formatter: function (value, row, column, data, default_formatter) {
		value = default_formatter(value, row, column, data);
		if (column.fieldname === "status" && data && data.status) {
			const style_map = {
				"Received": { bg: "#dbeafe", color: "#1d4ed8", border: "#93c5fd" },
				"In Progress": { bg: "#fef3c7", color: "#b45309", border: "#fcd34d" },
				"Work Completed": { bg: "#dcfce7", color: "#15803d", border: "#86efac" },
				"Delivered": { bg: "#f1f5f9", color: "#334155", border: "#cbd5e1" },
				"Draft": { bg: "#f3f4f6", color: "#4b5563", border: "#d1d5db" },
				"Cancelled": { bg: "#fee2e2", color: "#b91c1c", border: "#fca5a5" },
			};
			const st = style_map[data.status] || { bg: "#f3f4f6", color: "#374151", border: "#d1d5db" };
			const label = __(data.status);
			return `<span style="display:inline-block;padding:4px 14px;border-radius:999px;font-weight:700;background:${st.bg};color:${st.color};border:1px solid ${st.border};">${frappe.utils.escape_html(label)}</span>`;
		}
		return value;
	},
};
