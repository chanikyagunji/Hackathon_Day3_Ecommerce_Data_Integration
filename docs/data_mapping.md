# Data Mapping Document

## Orders (website + mobile to `Orders` and `Order_Items`)

| Central field | Website | Mobile app | Rule |
|---|---|---|---|
| order_id | website_order_id | mobile_order_id | `WEB:` or `APP:` + id |
| source_system | constant | constant | `WEBSITE` / `MOBILE_APP` |
| customer_id | customer_id | customer_mobile | alias table / mobile match |
| product_id | product_id | item_code | product master / `product_mapping.csv`, else `UNKNOWN` |
| order_date | order_date | purchase_date | ISO date; slash and dash dates read day-first |
| quantity | quantity | item_quantity | positive whole number, else NULL |
| unit_price | unit_price | selling_price | strip `₹ Rs INR ,`; must be above 0, else NULL |
| order_status | order_status | status | see below |

## Status standardisation

| Standard | Source values (any case) |
|---|---|
| PENDING | Pending, Placed, Confirmed, Processing |
| SHIPPED | Shipped, Dispatched |
| DELIVERED | Delivered, Completed |
| CANCELLED | Cancelled, Canceled |
| RETURNED | Returned |

## Other sources

| Source | Target | Transformation |
|---|---|---|
| customers | Customers, Customer_Alias | names title-cased, email lower-cased, mobile reduced to 10 digits |
| products | Products | price numeric, stock integer |
| product_mapping (reference) | Product_Mapping | item_code to product_id |
| payments | Payments | order_reference to order_id; status SUCCESS / FAILED / PENDING / REFUNDED |
| deliveries | Deliveries | order_reference to order_id; status DELIVERED / IN_TRANSIT / PENDING / RETURNED |

## Customer matching (never on name alone)

| Match found | Action |
|---|---|
| same mobile and same email | merge |
| same name and same mobile or email | merge |
| same mobile or email, different name | keep separate, log `SHARED_CONTACT_NOT_MERGED` |
| same name only | keep separate |

A mobile order whose number belongs to two customers is left unassigned and logged for manual review.

## Keys used to remove duplicates

| Source | Business key |
|---|---|
| website orders | website_order_id + product_id |
| mobile orders | mobile_order_id + item_code |
| customers, products, payments, deliveries | their own id |

If a key appears twice with different values, the last row wins and the conflict is logged.
