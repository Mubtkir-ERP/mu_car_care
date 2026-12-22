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
			fieldname: "refresh_interval",
			label: __("Auto Refresh Interval"),
			fieldtype: "Select",
			options: "\nOff\n60 (1 Min)\n120 (2 Min)\n300 (5 Min)\n600 (10 Min)",
			default: "120 (2 Min)",
		},
	],

	onload: function (report) {
		const status_styles = {
			"Received": { bg: "#dbeafe", color: "#1d4ed8", border: "#93c5fd" },
			"In Progress": { bg: "#fef3c7", color: "#b45309", border: "#fcd34d" },
			"Work Completed": { bg: "#dcfce7", color: "#15803d", border: "#86efac" },
			"Delivered": { bg: "#f1f5f9", color: "#334155", border: "#cbd5e1" },
			"Draft": { bg: "#f3f4f6", color: "#4b5563", border: "#d1d5db" },
			"Cancelled": { bg: "#fee2e2", color: "#b91c1c", border: "#fca5a5" },
		};

		function get_interval_seconds() {
			const val = report.get_filter_value("refresh_interval");
			const sec = parseInt(val, 10);
			return Number.isFinite(sec) && sec > 0 ? sec : 0;
		}

		function render_tv_overlay() {
			const overlay = document.getElementById("mu-tv-overlay");
			if (!overlay) return;
			const rows = report.data || [];
			const now_str = frappe.datetime.now_time().slice(0, 5);
			const sec = get_interval_seconds();
			const refresh_note = sec
				? `تحديث تلقائي كل ${Math.round(sec / 60)} دقيقة`
				: "التحديث التلقائي متوقف";

			const rows_html = rows.length
				? rows
						.map((r) => {
							const st = status_styles[r.status] || {
								bg: "#f3f4f6",
								color: "#374151",
								border: "#d1d5db",
							};
							return `
								<tr>
									<td style="padding:18px 24px;font-size:26px;font-weight:700;color:#0f172a;">${frappe.utils.escape_html(r.customer_name || "-")}</td>
									<td style="padding:18px 24px;font-size:24px;font-weight:600;color:#334155;">${frappe.utils.escape_html(r.vehicle_display || "-")}</td>
									<td style="padding:18px 24px;text-align:center;">
										<span style="display:inline-block;padding:8px 26px;border-radius:999px;font-size:22px;font-weight:800;background:${st.bg};color:${st.color};border:2px solid ${st.border};">
											${frappe.utils.escape_html(__(r.status || ""))}
										</span>
									</td>
								</tr>
							`;
						})
						.join("")
				: `<tr><td colspan="3" style="padding:48px;text-align:center;font-size:24px;color:#64748b;">لا توجد سيارات في الانتظار حالياً</td></tr>`;

			overlay.innerHTML = `
				<div style="max-width:1400px;margin:0 auto;padding:28px 36px;">
					<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:24px;padding-bottom:18px;border-bottom:2px solid #e2e8f0;">
						<div>
							<h1 style="margin:0;font-size:34px;font-weight:900;color:#1e3a8a;">شاشة متابعة حالة السيارات</h1>
							<div style="font-size:16px;color:#64748b;margin-top:4px;">${refresh_note} • آخر تحديث: <span dir="ltr">${now_str}</span></div>
						</div>
						<button type="button" id="mu-tv-exit-btn" style="padding:10px 22px;border-radius:10px;border:1px solid #cbd5e1;background:#fff;color:#334155;font-size:16px;font-weight:700;cursor:pointer;">
							✕ إغلاق وضع الشاشة الكبيرة
						</button>
					</div>
					<div style="background:#fff;border-radius:16px;overflow:hidden;box-shadow:0 10px 30px rgba(15,23,42,0.08);border:1px solid #e2e8f0;">
						<table style="width:100%;border-collapse:collapse;direction:rtl;">
							<thead>
								<tr style="background:#1e3a8a;color:#fff;">
									<th style="padding:18px 24px;text-align:right;font-size:22px;font-weight:800;width:38%;">اسم العميل</th>
									<th style="padding:18px 24px;text-align:right;font-size:22px;font-weight:800;width:34%;">نوع السيارة</th>
									<th style="padding:18px 24px;text-align:center;font-size:22px;font-weight:800;width:28%;">حالة الطلب</th>
								</tr>
							</thead>
							<tbody>${rows_html}</tbody>
						</table>
					</div>
				</div>
			`;

			const exitBtn = document.getElementById("mu-tv-exit-btn");
			if (exitBtn) {
				exitBtn.onclick = close_tv_overlay;
			}
		}

		function close_tv_overlay() {
			const overlay = document.getElementById("mu-tv-overlay");
			if (overlay) overlay.remove();
			if (document.fullscreenElement && document.exitFullscreen) {
				document.exitFullscreen().catch(() => {});
			}
		}

		report.page.add_inner_button(__("TV Display Mode"), function () {
			if (document.getElementById("mu-tv-overlay")) {
				close_tv_overlay();
				return;
			}
			const overlay = document.createElement("div");
			overlay.id = "mu-tv-overlay";
			overlay.setAttribute("dir", "rtl");
			overlay.style.cssText =
				"position:fixed;inset:0;z-index:99999;background:#f8fafc;overflow-y:auto;font-family:Cairo,Tajawal,Tahoma,Arial,sans-serif;";
			document.body.appendChild(overlay);
			render_tv_overlay();
			if (document.documentElement.requestFullscreen) {
				document.documentElement.requestFullscreen().catch(() => {});
			}
		});

		function setup_refresh_timer() {
			if (report._mu_refresh_timer) {
				clearInterval(report._mu_refresh_timer);
				report._mu_refresh_timer = null;
			}
			const sec = get_interval_seconds();
			if (!sec) return;
			report._mu_refresh_timer = setInterval(function () {
				if (frappe.get_route()[1] === "Vehicle Waiting Screen") {
					report.refresh().then(() => {
						if (document.getElementById("mu-tv-overlay")) {
							render_tv_overlay();
						}
					});
				}
			}, sec * 1000);
		}

		setup_refresh_timer();
		const interval_filter = report.get_filter("refresh_interval");
		if (interval_filter && interval_filter.$input) {
			interval_filter.$input.on("change", function () {
				setup_refresh_timer();
				if (document.getElementById("mu-tv-overlay")) {
					render_tv_overlay();
				}
			});
		}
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
			return `<span style="display:inline-block;padding:2px 10px;border-radius:999px;font-size:12px;font-weight:700;line-height:1.4;background:${st.bg};color:${st.color};border:1px solid ${st.border};">${frappe.utils.escape_html(label)}</span>`;
		}
		return value;
	},
};
