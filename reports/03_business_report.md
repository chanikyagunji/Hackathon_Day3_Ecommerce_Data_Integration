# Business Intelligence Report

Data is synthetic. Revenue excludes cancelled and returned orders, and orders whose price or quantity is invalid.

## 25 orders by source

| source_system | total_orders | revenue_orders | revenue |
|---|---|---|---|
| MOBILE_APP | 246 | 214 | 504386.00 |
| WEBSITE | 274 | 228 | 612299.00 |

## 26a sales by category

| category | units | revenue |
|---|---|---|
| Electronics | 245 | 509455.00 |
| Fashion | 153 | 340547.00 |
| Home & Kitchen | 146 | 179704.00 |
| Books | 57 | 43280.00 |
| Beauty | 49 | 41701.00 |
| Unmapped | 2 | 1998.00 |

## 26b top 10 products

| product_id | product_name | units | revenue |
|---|---|---|---|
| PROD107 | Running Shoes | 87 | 243513.00 |
| PROD101 | Wireless Earbuds | 66 | 98934.00 |
| PROD102 | Smart Watch | 59 | 176941.00 |
| PROD115 | LED Desk Lamp | 54 | 59346.00 |
| PROD116 | Water Bottle | 40 | 15960.00 |
| PROD106 | Gaming Mouse | 35 | 62965.00 |
| PROD105 | USB-C Charger | 34 | 33966.00 |
| PROD103 | Bluetooth Speaker | 32 | 111968.00 |
| PROD122 | Hair Dryer | 31 | 35619.00 |
| PROD118 | SQL Fundamentals | 31 | 19220.00 |

## 27 top 10 customers

| customer_id | customer_name | city | orders | purchase_value |
|---|---|---|---|---|
| CUST0049 | Priya Singh | Delhi | 17 | 54246.00 |
| CUST0058 | Sai Das | Hyderabad | 7 | 33785.00 |
| CUST0055 | Vivaan Das | Mumbai | 9 | 27635.00 |
| CUST0007 | Sai Rao | Ahmedabad | 10 | 26983.00 |
| CUST0005 | Rohan Joshi | Hyderabad | 9 | 25437.00 |
| CUST0017 | Pooja Rao | Kolkata | 2 | 24391.00 |
| CUST0040 | Nikhil Patel | Ahmedabad | 7 | 20952.00 |
| CUST0057 | Neha Reddy | Delhi | 8 | 20637.00 |
| CUST0034 | Diya Rao | Pune | 7 | 19937.00 |
| CUST0052 | Priya Joshi | Ahmedabad | 11 | 19758.00 |

## 28a daily revenue

157 rows, first 10 shown. Full list: `business/28a_daily_revenue.csv`.

| order_date | orders | revenue |
|---|---|---|
| 2026-07-01 | 2 | 7196.00 |
| 2026-07-02 | 4 | 8166.00 |
| 2026-07-03 | 4 | 4596.00 |
| 2026-07-04 | 5 | 20462.00 |
| 2026-07-05 | 2 | 11996.00 |
| 2026-07-08 | 3 | 9137.00 |
| 2026-07-10 | 2 | 6847.00 |
| 2026-07-11 | 5 | 6765.00 |
| 2026-07-12 | 5 | 18033.00 |
| 2026-07-13 | 1 | 2999.00 |

## 28b monthly revenue

| month | orders | revenue |
|---|---|---|
| 2026-07 | 77 | 207876.00 |
| 2026-08 | 86 | 198843.00 |
| 2026-09 | 77 | 168681.00 |
| 2026-10 | 76 | 215211.00 |
| 2026-11 | 82 | 217030.00 |
| 2026-12 | 44 | 109044.00 |

## 29a payment method summary

| payment_method | attempts | successful | failed | collected |
|---|---|---|---|---|
| UPI | 184 | 155 | 23 | 393458.00 |
| Debit Card | 95 | 78 | 14 | 187988.00 |
| Credit Card | 82 | 71 | 8 | 181266.00 |
| COD | 89 | 69 | 18 | 162663.00 |
| Net Banking | 84 | 67 | 14 | 162371.00 |

## 29b failed payments

77 rows, first 10 shown. Full list: `business/29b_failed_payments.csv`.

| payment_id | order_reference | payment_date | payment_method | payment_amount |
|---|---|---|---|---|
| PAY00482 | MOB5229 | 2026-07-01 | Net Banking | 2499.00 |
| PAY00346 | WEB1181 | 2026-07-03 | Net Banking | 799.00 |
| PAY00448 | WEB1233 | 2026-07-08 | Credit Card | 5018.00 |
| PAY00040 | MOB5025 | 2026-07-11 | UPI | 2799.00 |
| PAY00109 | MOB5053 | 2026-07-12 | Net Banking | 8397.00 |
| PAY00423 | WEB1218 | 2026-07-16 | Net Banking | 1999.00 |
| PAY00354 | WEB1187 | 2026-07-20 | Net Banking | 399.00 |
| PAY00049 | MOB5027 | 2026-07-21 | UPI | 899.00 |
| PAY00301 | WEB1156 | 2026-07-22 | UPI | 8997.00 |
| PAY00230 | MOB5103 | 2026-07-25 | UPI | 3598.00 |

## 30 cancelled and pending delivery

177 rows, first 10 shown. Full list: `business/30_cancelled_and_pending_delivery.csv`.

| bucket | order_id | order_date | order_status | delivery_state | order_amount |
|---|---|---|---|---|---|
| CANCELLED | APP:MOB5229 | 2026-07-01 | CANCELLED | NO_RECORD | 2499.00 |
| CANCELLED | WEB:WEB1188 | 2026-07-09 | CANCELLED | NO_RECORD | 1799.00 |
| CANCELLED | WEB:WEB1130 | 2026-07-19 | CANCELLED | NO_RECORD | 449.00 |
| CANCELLED | WEB:WEB1156 | 2026-07-22 | CANCELLED | NO_RECORD | 8997.00 |
| CANCELLED | APP:MOB5009 | 2026-07-26 | CANCELLED | NO_RECORD | 1499.00 |
| CANCELLED | WEB:WEB1010 | 2026-07-30 | CANCELLED | NO_RECORD | 899.00 |
| CANCELLED | APP:MOB5163 | 2026-08-05 | CANCELLED | NO_RECORD | 7497.00 |
| CANCELLED | APP:MOB5231 | 2026-08-11 | CANCELLED | NO_RECORD | 2199.00 |
| CANCELLED | APP:MOB5207 | 2026-08-14 | CANCELLED | NO_RECORD | 2198.00 |
| CANCELLED | APP:MOB5240 | 2026-08-15 | CANCELLED | DELIVERED | 2999.00 |

## 31 delivered vs returned

| source_system | delivered | returned | return_rate_pct |
|---|---|---|---|
| MOBILE_APP | 154 | 14 | 8.33 |
| WEBSITE | 158 | 17 | 9.71 |

## 32 city summary

| city | customers | orders | revenue |
|---|---|---|---|
| Delhi | 20 | 92 | 230368.00 |
| Ahmedabad | 13 | 76 | 159374.00 |
| Pune | 16 | 60 | 156234.00 |
| Hyderabad | 11 | 54 | 138249.00 |
| Mumbai | 10 | 39 | 114467.00 |
| Kolkata | 12 | 38 | 109167.00 |
| Bengaluru | 16 | 46 | 108710.00 |
| Chennai | 8 | 30 | 74177.00 |
| Unknown | 0 | 7 | 25939.00 |

## 33 low stock high sales

| product_id | product_name | stock_quantity | units_sold |
|---|---|---|---|
| PROD107 | Running Shoes | 11 | 87 |
| PROD101 | Wireless Earbuds | 12 | 66 |
| PROD102 | Smart Watch | 3 | 59 |
| PROD115 | LED Desk Lamp | 6 | 54 |

## 34 repeat customers

90 rows, first 10 shown. Full list: `business/34_repeat_customers.csv`.

| customer_id | customer_name | orders | channels | purchase_value |
|---|---|---|---|---|
| CUST0049 | Priya Singh | 17 | 2 | 54246.00 |
| CUST0052 | Priya Joshi | 11 | 2 | 19758.00 |
| CUST0007 | Sai Rao | 10 | 2 | 26983.00 |
| CUST0022 | Nikhil Sharma | 10 | 2 | 14852.00 |
| CUST0055 | Vivaan Das | 9 | 2 | 27635.00 |
| CUST0005 | Rohan Joshi | 9 | 2 | 25437.00 |
| CUST0057 | Neha Reddy | 8 | 2 | 20637.00 |
| CUST0061 | Ananya Rao | 8 | 2 | 18130.00 |
| CUST0010 | Ishaan Verma | 8 | 2 | 12991.00 |
| CUST0058 | Sai Das | 7 | 2 | 33785.00 |

## 35 payment amount differs

17 rows, first 10 shown. Full list: `business/35_payment_amount_differs.csv`.

| order_id | order_amount | paid_amount | difference | detail |
|---|---|---|---|---|
| APP:MOB5004 | 449.00 | 399.00 | -50.00 | Underpaid |
| APP:MOB5014 | 2199.00 | 0.00 | -2199.00 | Underpaid |
| APP:MOB5062 | 8397.00 | 8297.00 | -100.00 | Underpaid |
| APP:MOB5065 | 2998.00 | 2498.00 | -500.00 | Underpaid |
| APP:MOB5071 | 2298.00 | 1798.00 | -500.00 | Underpaid |
| APP:MOB5157 | 2799.00 | 2699.00 | -100.00 | Underpaid |
| APP:MOB5188 | 3299.00 | 2799.00 | -500.00 | Underpaid |
| APP:MOB5246 | 990.00 | 490.00 | -500.00 | Underpaid |
| WEB:WEB1014 | 1499.00 | 1299.00 | -200.00 | Underpaid |
| WEB:WEB1048 | 898.00 | 798.00 | -100.00 | Underpaid |
