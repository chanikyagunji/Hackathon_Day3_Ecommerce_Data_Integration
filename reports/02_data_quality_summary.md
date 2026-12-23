# Data Quality Summary

## Records in the central database

| table_name | records |
|---|---|
| Customers | 122 |
| Products | 23 |
| Orders | 520 |
| Order_Items | 575 |
| Payments | 534 |
| Deliveries | 393 |

Products includes one `UNKNOWN` placeholder for unmapped references.

## Issues detected

| source | issue | records |
|---|---|---|
| customers | DUPLICATE_CUSTOMER_MERGED | 6 |
| customers | EXACT_DUPLICATE_ROW_REMOVED | 2 |
| customers | SHARED_CONTACT_NOT_MERGED | 1 |
| deliveries | EXACT_DUPLICATE_ROW_REMOVED | 4 |
| mobile_orders | AMBIGUOUS_MOBILE_NEEDS_REVIEW | 5 |
| mobile_orders | EXACT_DUPLICATE_ROW_REMOVED | 6 |
| mobile_orders | INVALID_PRICE | 1 |
| mobile_orders | INVALID_PRODUCT_REFERENCE | 1 |
| mobile_orders | UNMATCHED_CUSTOMER | 7 |
| payments | EXACT_DUPLICATE_ROW_REMOVED | 5 |
| payments | INVALID_PAYMENT_AMOUNT | 1 |
| website_orders | EXACT_DUPLICATE_ROW_REMOVED | 8 |
| website_orders | INVALID_PRICE | 1 |
| website_orders | INVALID_PRODUCT_REFERENCE | 1 |
| website_orders | INVALID_QUANTITY | 1 |
| website_orders | UNMATCHED_CUSTOMER | 2 |

Record-level detail: `data/processed/data_quality_issues.csv`.
