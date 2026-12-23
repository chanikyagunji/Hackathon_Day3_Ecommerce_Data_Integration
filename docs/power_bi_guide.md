# Building the Power BI version

1. Power BI Desktop, Get data, MySQL database: server `localhost`, database `ShopSphere_Ecommerce_DB`.
   (Or Get data, Text/CSV, and load `data/processed/unified_orders.csv` and `reports/reconciliation/all_issues.csv`.)
2. Load `v_unified_orders` and `v_reconciliation`; relate them on `order_id`.
3. Measures:

```
Total Orders  = DISTINCTCOUNT(v_unified_orders[order_id])
Total Revenue = CALCULATE(SUM(v_unified_orders[line_amount]), v_unified_orders[is_revenue] = 1)
Issue Count   = COUNTROWS(v_reconciliation)
```

4. Visuals: cards for the three measures; columns by `source_system` and `category`; a line by `order_date`
   (month); bar charts for top products and customers; donuts for `payment_state` and `delivery_state`.
5. Slicers: `order_date`, `source_system`, `city`, `category`, `order_status`.
