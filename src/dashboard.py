"""Stage 07: Excel management dashboard. Filter cells drive every table and chart through formulas."""
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

from src.common import ROOT, connect, query

OUTPUT = ROOT / "dashboard" / "ShopSphere_Dashboard.xlsx"
NAVY, BLUE, PALE, INPUT = "1F3864", "2F5597", "D9E2F3", "FFF2CC"
ISSUES = ["ORDER_WITHOUT_PAYMENT", "AMOUNT_MISMATCH", "CANCELLED_BUT_PAID", "PAID_WITHOUT_DELIVERY",
          "DELIVERED_BUT_CANCELLED"]
ORPHANS = ["PAYMENT_WITHOUT_ORDER", "DELIVERY_WITHOUT_ORDER"]
MONEY = '₹#,##0;-₹#,##0'
thin = Side(style="thin", color="BFBFBF")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)


def cell(ws, ref, value=None, fmt=None, bold=False, fill=None, color="000000", size=10):
    c = ws[ref]
    if value is not None:
        c.value = value
    c.font = Font(name="Calibri", bold=bold, color=color, size=size)
    if fill:
        c.fill = PatternFill("solid", fgColor=fill)
    if fmt:
        c.number_format = fmt
    return c


def table(ws, row, col, headers, rows, formats):
    """Write a small bordered table; returns the last row used."""
    letters = "ABCDEFGHIJKLMN"
    for i, header in enumerate(headers):
        cell(ws, f"{letters[col + i]}{row}", header, bold=True, fill=BLUE, color="FFFFFF").border = BORDER
    for r, values in enumerate(rows, start=row + 1):
        for i, value in enumerate(values):
            cell(ws, f"{letters[col + i]}{r}", value, fmt=formats[i]).border = BORDER
    return row + len(rows)


def fetch():
    conn = connect()
    lines = query(conn, """
        SELECT u.*, s.order_amount FROM v_unified_orders u JOIN v_order_summary s ON s.order_id = u.order_id
        ORDER BY u.order_date, u.order_id, u.source_code""")
    recon = query(conn, "SELECT * FROM v_reconciliation ORDER BY issue_type, reference")
    conn.close()
    return lines, recon


def main(output=OUTPUT):
    lines, recon = fetch()
    wb = Workbook()
    dash, data, calc, issues_ws, lists = (wb.active, wb.create_sheet("Data"), wb.create_sheet("Calc"),
                                          wb.create_sheet("Reconciliation"), wb.create_sheet("Lists"))
    dash.title = "Dashboard"
    n = len(lines) + 1

    # ---- Data: one row per order line --------------------------------------
    headers = ["order_id", "source", "order_date", "city", "category", "product", "customer_id", "customer",
               "order_status", "payment_status", "delivery_status", "month", "revenue", "units", *ISSUES,
               "issue_total", "include", "count_order"]
    data.append(headers)
    flags = {kind: set(recon.loc[recon.issue_type == kind, "order_id"]) for kind in ISSUES}
    for r, x in enumerate(lines.to_dict("records"), start=2):
        counted = x["is_revenue"] == 1 and x["order_amount"] is not None
        hits = [1 if x["order_id"] in flags[k] else 0 for k in ISSUES]
        dated = x["order_date"] is not None
        include = (f'=IF(AND(OR(Dashboard!$B$4="All",B{r}=Dashboard!$B$4),OR(Dashboard!$D$4="All",D{r}=Dashboard!$D$4),'
                   f'OR(Dashboard!$F$4="All",E{r}=Dashboard!$F$4),OR(Dashboard!$H$4="All",I{r}=Dashboard!$H$4),'
                   f'OR(C{r}="",AND(C{r}>=Dashboard!$J$4,C{r}<=Dashboard!$L$4))),1,0)')
        first = f"=IF(AND(U{r}=1,COUNTIFS(A$1:A{r - 1},A{r},U$1:U{r - 1},1)=0),1,0)"
        data.append([x["order_id"], x["source_system"], x["order_date"], x["city"] or "Unknown", x["category"],
                     x["product_name"], x["customer_id"] or "", x["customer_name"] or "Unknown", x["order_status"],
                     x["payment_state"], x["delivery_state"],
                     x["order_date"].strftime("%Y-%m") if dated else "",
                     float(x["line_amount"]) if counted else 0, int(x["quantity"]) if counted else 0,
                     *hits, sum(hits), include, first])
        data[f"C{r}"].number_format = "yyyy-mm-dd"
    for i, width in enumerate([14, 12, 12, 12, 16, 24, 12, 20, 13, 14, 14, 9, 11, 7], start=1):
        data.column_dimensions[data.cell(1, i).column_letter].width = width
    for c in data[1]:
        c.font = Font(bold=True)
    data.freeze_panes = "B2"
    data.auto_filter.ref = f"A1:V{n}"

    def rng(column):
        return f"Data!${column}$2:${column}${n}"

    INC, ONE = rng("U"), rng("V")

    # ---- Lists for drop-downs ---------------------------------------------
    cities = sorted({x or "Unknown" for x in lines.city})
    categories = sorted(set(lines.category))
    statuses = sorted(set(lines.order_status))
    for col, values in zip("ABCD", [["All", "WEBSITE", "MOBILE_APP"], ["All", *cities],
                                    ["All", *categories], ["All", *statuses]]):
        for i, value in enumerate(values, start=1):
            lists[f"{col}{i}"] = value
    lists.sheet_state = "hidden"

    # ---- Dashboard ---------------------------------------------------------
    dash.sheet_view.showGridLines = False
    for col, width in zip("ABCDEFGHIJKL", [26, 14, 14, 14, 14, 16, 12, 14, 11, 13, 9, 13]):
        dash.column_dimensions[col].width = width
    dash.merge_cells("A1:L1")
    cell(dash, "A1", "ShopSphere Management Dashboard (synthetic data)", bold=True, fill=NAVY,
         color="FFFFFF", size=18).alignment = Alignment(vertical="center")
    dash.row_dimensions[1].height = 32
    cell(dash, "A2", "Change the yellow cells to filter. Revenue excludes cancelled and returned orders.",
         color="595959")
    for label, ref, value, source in [("Source", "B4", "All", "$A$1:$A$3"), ("City", "D4", "All", f"$B$1:$B${len(cities) + 1}"),
                                      ("Category", "F4", "All", f"$C$1:$C${len(categories) + 1}"),
                                      ("Status", "H4", "All", f"$D$1:$D${len(statuses) + 1}")]:
        cell(dash, f"{chr(ord(ref[0]) - 1)}4", label, bold=True).alignment = Alignment(horizontal="right")
        cell(dash, ref, value, fill=INPUT).border = BORDER
        dv = DataValidation(type="list", formula1=f"Lists!{source}", allow_blank=False, showErrorMessage=True)
        dash.add_data_validation(dv)
        dv.add(ref)
    dates = [d for d in lines.order_date if d is not None]
    for label, ref, value in [("From", "J4", min(dates)), ("To", "L4", max(dates))]:
        cell(dash, f"{chr(ord(ref[0]) - 1)}4", label, bold=True).alignment = Alignment(horizontal="right")
        cell(dash, ref, value, fmt="yyyy-mm-dd", fill=INPUT).border = BORDER

    kpis = [("A", "Total orders", f"=SUM({ONE})", "#,##0"),
            ("C", "Total revenue", f"=SUMIFS({rng('M')},{INC},1)", MONEY),
            ("E", "Average order value", f'=IFERROR(C7/COUNTIFS({ONE},1,{rng("M")},">0"),0)', MONEY),
            ("G", "Units sold", f"=SUMIFS({rng('N')},{INC},1)", "#,##0"),
            ("I", "Order issues", f"=SUMIFS({rng('T')},{ONE},1)", "#,##0")]
    for col, label, formula, fmt in kpis:
        nxt = chr(ord(col) + 1)
        dash.merge_cells(f"{col}6:{nxt}6")
        dash.merge_cells(f"{col}7:{nxt}7")
        cell(dash, f"{col}6", label, fill=PALE, color=NAVY).alignment = Alignment(horizontal="center")
        cell(dash, f"{col}7", formula, fmt=fmt, bold=True, fill=PALE, color=NAVY, size=20).alignment = Alignment(horizontal="center")
    dash.row_dimensions[7].height = 30

    def section(row, title):
        cell(dash, f"A{row}", title, bold=True, color=NAVY, size=12)

    section(9, "Website vs mobile app")
    end = table(dash, 10, 0, ["Source", "Orders", "Revenue"],
                [[s, f'=COUNTIFS({rng("B")},A{11 + i},{ONE},1)', f'=SUMIFS({rng("M")},{rng("B")},A{11 + i},{INC},1)']
                 for i, s in enumerate(["WEBSITE", "MOBILE_APP"])], ["@", "#,##0", MONEY])

    months = sorted({d.strftime("%Y-%m") for d in dates})
    section(end + 2, "Monthly revenue trend")
    m0 = end + 3
    end = table(dash, m0, 0, ["Month", "Revenue"],
                [[m, f'=SUMIFS({rng("M")},{rng("L")},A{m0 + 1 + i},{INC},1)'] for i, m in enumerate(months)], ["@", MONEY])
    m1 = end

    section(end + 2, "Product category performance")
    c0 = end + 3
    end = table(dash, c0, 0, ["Category", "Units", "Revenue"],
                [[c, f'=SUMIFS({rng("N")},{rng("E")},A{c0 + 1 + i},{INC},1)',
                  f'=SUMIFS({rng("M")},{rng("E")},A{c0 + 1 + i},{INC},1)'] for i, c in enumerate(categories)],
                ["@", "#,##0", MONEY])
    c1 = end

    # Calc: per-product and per-customer totals, ranked with a tie-break.
    def ranking(col0, names, key_col, value_col):
        a, b, c = col0
        for i, (key, label) in enumerate(names, start=1):
            calc[f"{a}{i}"] = label
            calc[f"{b}{i}"] = f'=SUMIFS({rng(value_col)},{rng(key_col)},"{key}",{INC},1)'
            calc[f"{c}{i}"] = f"={b}{i}+{1000 - i}/1000000"
        return len(names)

    products = [(p, p) for p in sorted(set(lines.product_name)) if p != "Unmapped product"]
    np_ = ranking("ABC", products, "F", "N")
    for i, (key, _) in enumerate(products, start=1):
        calc[f"D{i}"] = f'=SUMIFS({rng("M")},{rng("F")},"{key}",{INC},1)'
    people = sorted({(x.customer_id, f"{x.customer_name} ({x.customer_id})")
                     for x in lines.itertuples() if x.customer_id})
    nc = ranking("FGH", people, "G", "M")

    def top(ref, label_col, score_col, value_col, size, rank):
        match = f"MATCH(LARGE(Calc!${score_col}$1:${score_col}${size},{rank}),Calc!${score_col}$1:${score_col}${size},0)"
        return f'=IF(INDEX(Calc!${value_col}$1:${value_col}${size},{match})=0,"{"" if ref == "name" else 0}",' \
               f'INDEX(Calc!${label_col if ref == "name" else ref}$1:${label_col if ref == "name" else ref}${size},{match}))'

    section(end + 2, "Top 10 products by units")
    p0 = end + 3
    end = table(dash, p0, 0, ["Product", "Units", "Revenue"],
                [[top("name", "A", "C", "B", np_, k), top("B", "A", "C", "B", np_, k), top("D", "A", "C", "B", np_, k)]
                 for k in range(1, 11)], ["@", "#,##0", MONEY])
    p1 = end

    section(end + 2, "Top 10 customers by purchase value")
    end = table(dash, end + 3, 0, ["Customer", "Purchase value"],
                [[top("name", "F", "H", "G", nc, k), top("G", "F", "H", "G", nc, k)] for k in range(1, 11)],
                ["@", MONEY])

    section(end + 2, "Payment status (orders)")
    s0 = end + 3
    end = table(dash, s0, 0, ["Payment status", "Orders"],
                [[s, f'=COUNTIFS({rng("J")},A{s0 + 1 + i},{ONE},1)']
                 for i, s in enumerate(["SUCCESS", "PENDING", "FAILED", "REFUNDED", "NO_RECORD"])], ["@", "#,##0"])
    section(end + 2, "Delivery status (orders)")
    d0 = end + 3
    end = table(dash, d0, 0, ["Delivery status", "Orders"],
                [[s, f'=COUNTIFS({rng("K")},A{d0 + 1 + i},{ONE},1)']
                 for i, s in enumerate(["DELIVERED", "IN_TRANSIT", "PENDING", "RETURNED", "NO_RECORD"])], ["@", "#,##0"])
    section(end + 2, "Reconciliation issues")
    letters = "OPQRS"
    end = table(dash, end + 3, 0, ["Issue", "Count"],
                [[k, f"=SUMIFS({rng(letters[i])},{ONE},1)"] for i, k in enumerate(ISSUES)], ["@", "#,##0"])
    cell(dash, f"A{end + 2}", "Not filterable (no matching order)", color="595959")
    table(dash, end + 3, 0, ["Issue", "Count"],
          [[k, int((recon.issue_type == k).sum())] for k in ORPHANS], ["@", "#,##0"])

    def chart(kind, title, anchor, label_rows, value_col, horizontal=False):
        first, last = label_rows
        ch = LineChart() if kind == "line" else BarChart()
        if horizontal:
            ch.type = "bar"
            ch.x_axis.scaling.orientation = "maxMin"
        ch.title, ch.legend, ch.width, ch.height = title, None, 17, 6.8
        ch.add_data(Reference(dash, min_col=value_col, min_row=first, max_row=last), titles_from_data=True)
        ch.set_categories(Reference(dash, min_col=1, min_row=first + 1, max_row=last))
        ch.x_axis.delete = ch.y_axis.delete = False
        if kind == "line":
            ch.series[0].smooth = False
        dash.add_chart(ch, anchor)

    chart("bar", "Revenue: website vs mobile app", "E9", (10, 12), 3)
    chart("line", "Monthly revenue", "E23", (m0, m1), 2)
    chart("bar", "Revenue by category", "E37", (c0, c1), 3)
    chart("bar", "Top products (units)", "E51", (p0, p1), 2, horizontal=True)
    chart("bar", "Payment status", "E65", (s0, s0 + 5), 2)
    chart("bar", "Delivery status", "E79", (d0, d0 + 5), 2)

    # ---- Reconciliation detail --------------------------------------------
    cols = ["issue_type", "severity", "reference", "order_amount", "paid_amount", "difference", "detail"]
    issues_ws.append(cols)
    for x in recon[cols].itertuples(index=False):
        issues_ws.append([None if v is None else float(v) if i in (3, 4, 5) else v for i, v in enumerate(x)])
    for col, width in zip("ABCDEFG", [28, 10, 14, 14, 14, 12, 52]):
        issues_ws.column_dimensions[col].width = width
    for c in issues_ws[1]:
        c.font = Font(bold=True)
    for row in issues_ws.iter_rows(min_row=2, min_col=4, max_col=6):
        for c in row:
            c.number_format = MONEY
    issues_ws.auto_filter.ref = f"A1:G{len(recon) + 1}"
    issues_ws.freeze_panes = "A2"
    for ws in (calc,):
        ws.sheet_state = "hidden"

    dash.page_setup.orientation = "portrait"
    dash.sheet_properties.pageSetUpPr.fitToPage = True
    dash.page_setup.fitToWidth = dash.page_setup.fitToHeight = 1
    dash.print_area = f"A1:L{max(dash.max_row, 92)}"
    output.parent.mkdir(exist_ok=True)
    wb.save(output)
    print(f"Dashboard written: {output.relative_to(ROOT) if output.is_relative_to(ROOT) else output}")


if __name__ == "__main__":
    main()
