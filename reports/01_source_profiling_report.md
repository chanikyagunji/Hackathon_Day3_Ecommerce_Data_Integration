# Source Data Profiling Report

| dataset | records | columns | exact_duplicate_rows | rows_repeating_a_business_key | missing_values | business_key |
|---|---|---|---|---|---|---|
| website_orders | 318 | 7 | 8 | 8 | 1 | website_order_id + product_id |
| mobile_orders | 271 | 7 | 6 | 6 | 0 | mobile_order_id + item_code |
| customers | 130 | 6 | 2 | 2 | 0 | customer_id |
| products | 22 | 6 | 0 | 0 | 0 | product_id |
| payments | 539 | 6 | 5 | 5 | 0 | payment_id |
| deliveries | 397 | 6 | 4 | 4 | 62 | delivery_id |

## website_orders

| column | inferred_type | missing | distinct | sample |
|---|---|---|---|---|
| website_order_id | str | 0 | 274 | WEB1001 |
| customer_id | str | 1 | 103 | CUST0090 |
| product_id | str | 0 | 23 | PROD101 |
| order_date | str | 0 | 241 | 12 Sep 2026 |
| quantity | int64 | 0 | 4 | 1 |
| unit_price | int64 | 0 | 23 | 1499 |
| order_status | str | 0 | 15 | pending |

## mobile_orders

| column | inferred_type | missing | distinct | sample |
|---|---|---|---|---|
| mobile_order_id | str | 0 | 246 | MOB5001 |
| customer_mobile | str | 0 | 205 | 919298471886 |
| item_code | str | 0 | 23 | ITEM515 |
| purchase_date | str | 0 | 217 | 2026-08-02 |
| item_quantity | int64 | 0 | 3 | 2 |
| selling_price | str | 0 | 65 | 1099 |
| status | str | 0 | 5 | Completed |

## customers

| column | inferred_type | missing | distinct | sample |
|---|---|---|---|---|
| customer_id | str | 0 | 128 | CUST0001 |
| customer_name | str | 0 | 102 | Sai Reddy |
| email | str | 0 | 128 | sai.reddy1@example.com |
| mobile_number | str | 0 | 127 | +91 94079 43839 |
| city | str | 0 | 8 | Bengaluru |
| registration_date | str | 0 | 118 | 03/07/2025 |

## products

| column | inferred_type | missing | distinct | sample |
|---|---|---|---|---|
| product_id | str | 0 | 22 | PROD101 |
| product_name | str | 0 | 22 | Wireless Earbuds |
| category | str | 0 | 5 | Electronics |
| brand | str | 0 | 22 | boAt |
| unit_price | int64 | 0 | 22 | 1499 |
| stock_quantity | int64 | 0 | 21 | 12 |

## payments

| column | inferred_type | missing | distinct | sample |
|---|---|---|---|---|
| payment_id | str | 0 | 534 | PAY00001 |
| order_reference | str | 0 | 500 | MOB5001 |
| payment_date | str | 0 | 368 | 02-08-2026 |
| payment_method | str | 0 | 5 | Debit Card |
| payment_amount | int64 | 0 | 107 | 2198 |
| payment_status | str | 0 | 3 | Success |

## deliveries

| column | inferred_type | missing | distinct | sample |
|---|---|---|---|---|
| delivery_id | str | 0 | 393 | DEL00001 |
| order_reference | str | 0 | 393 | MOB5001 |
| courier_partner | str | 0 | 4 | Delhivery |
| dispatch_date | str | 0 | 297 | 03/08/2026 |
| delivery_date | str | 62 | 255 | 2026-08-07 |
| delivery_status | str | 0 | 3 | Delivered |

## Website vs mobile order structure

| website | mobile | unified |
|---|---|---|
| website_order_id | mobile_order_id | order_id (WEB:/APP: prefix) |
| customer_id | customer_mobile | customer_id via mobile match |
| product_id | item_code | product_id via mapping table |
| order_date | purchase_date | order_date (ISO) |
| quantity | item_quantity | quantity |
| unit_price | selling_price | unit_price |
| order_status | status | order_status |

## Common business keys

- `customer_id`: website orders to customer master. Mobile orders link through `mobile_number`.
- `product_id`: website orders to product master. Mobile `item_code` needs `data/reference/product_mapping.csv`.
- `order_reference`: payments and deliveries to the source order id.
