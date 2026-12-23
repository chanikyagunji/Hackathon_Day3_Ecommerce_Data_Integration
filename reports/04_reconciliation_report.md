# Order Reconciliation Report

**Total issues: 117**

| issue_type | severity | records |
|---|---|---|
| AMOUNT_MISMATCH | HIGH | 17 |
| CANCELLED_BUT_PAID | CRITICAL | 15 |
| DELIVERED_BUT_CANCELLED | CRITICAL | 4 |
| DELIVERY_WITHOUT_ORDER | MEDIUM | 1 |
| ORDER_WITHOUT_PAYMENT | HIGH | 23 |
| PAID_WITHOUT_DELIVERY | HIGH | 16 |
| PAID_WITHOUT_DELIVERY | LOW | 38 |
| PAYMENT_WITHOUT_ORDER | HIGH | 3 |

## AMOUNT_MISMATCH

| reference | order_amount | paid_amount | difference | detail |
|---|---|---|---|---|
| MOB5004 | 449.00 | 399.00 | -50.00 | Underpaid |
| MOB5014 | 2199.00 | 0.00 | -2199.00 | Underpaid |
| MOB5062 | 8397.00 | 8297.00 | -100.00 | Underpaid |
| MOB5065 | 2998.00 | 2498.00 | -500.00 | Underpaid |
| MOB5071 | 2298.00 | 1798.00 | -500.00 | Underpaid |
| MOB5157 | 2799.00 | 2699.00 | -100.00 | Underpaid |
| MOB5188 | 3299.00 | 2799.00 | -500.00 | Underpaid |
| MOB5246 | 990.00 | 490.00 | -500.00 | Underpaid |
| WEB1014 | 1499.00 | 1299.00 | -200.00 | Underpaid |
| WEB1048 | 898.00 | 798.00 | -100.00 | Underpaid |

Showing 10 of 17. Full list: `reconciliation/amount_mismatch.csv`.

## CANCELLED_BUT_PAID

| reference | order_amount | paid_amount | difference | detail |
|---|---|---|---|---|
| MOB5009 | 1499.00 | 1499.00 |  | Refund to be verified |
| MOB5070 | 2799.00 | 2799.00 |  | Refund to be verified |
| MOB5109 | 2999.00 | 2999.00 |  | Refund to be verified |
| MOB5196 | 3299.00 | 3299.00 |  | Refund to be verified |
| WEB1019 | 1099.00 | 1099.00 |  | Refund to be verified |
| WEB1030 | 2499.00 | 2499.00 |  | Refund to be verified |
| WEB1077 | 3499.00 | 3499.00 |  | Refund to be verified |
| WEB1093 | 4497.00 | 4497.00 |  | Refund to be verified |
| WEB1102 | 798.00 | 798.00 |  | Refund to be verified |
| WEB1130 | 449.00 | 449.00 |  | Refund to be verified |

Showing 10 of 15. Full list: `reconciliation/cancelled_but_paid.csv`.

## DELIVERED_BUT_CANCELLED

| reference | order_amount | paid_amount | difference | detail |
|---|---|---|---|---|
| MOB5146 | 1099.00 |  |  | Courier reports delivered for a cancelled order |
| MOB5240 | 2999.00 |  |  | Courier reports delivered for a cancelled order |
| WEB1149 | 1799.00 |  |  | Courier reports delivered for a cancelled order |
| WEB1247 | 798.00 |  |  | Courier reports delivered for a cancelled order |

## DELIVERY_WITHOUT_ORDER

| reference | order_amount | paid_amount | difference | detail |
|---|---|---|---|---|
| WEB9996 |  |  |  | DEL90001 DELIVERED |

## ORDER_WITHOUT_PAYMENT

| reference | order_amount | paid_amount | difference | detail |
|---|---|---|---|---|
| MOB5041 | 199.00 |  |  | Order status DELIVERED |
| MOB5052 | 799.00 |  |  | Order status DELIVERED |
| MOB5055 | 3439.00 |  |  | Order status DELIVERED |
| MOB5057 | 1499.00 |  |  | Order status DELIVERED |
| MOB5078 | 2799.00 |  |  | Order status DELIVERED |
| MOB5096 | 2447.00 |  |  | Order status DELIVERED |
| MOB5142 | 5598.00 |  |  | Order status DELIVERED |
| MOB5186 | 2499.00 |  |  | Order status DELIVERED |
| MOB5203 | 1499.00 |  |  | Order status DELIVERED |
| MOB5205 | 1099.00 |  |  | Order status DELIVERED |

Showing 10 of 23. Full list: `reconciliation/order_without_payment.csv`.

## PAID_WITHOUT_DELIVERY

| reference | order_amount | paid_amount | difference | detail |
|---|---|---|---|---|
| MOB5005 | 1998.00 | 1998.00 |  | Order is DELIVERED but has no delivery record |
| MOB5016 | 3499.00 | 3499.00 |  | Awaiting dispatch |
| MOB5028 | 1499.00 | 1499.00 |  | Order is DELIVERED but has no delivery record |
| MOB5032 | 2499.00 | 2499.00 |  | Awaiting dispatch |
| MOB5034 | 2799.00 | 2799.00 |  | Awaiting dispatch |
| MOB5051 | 2998.00 | 2998.00 |  | Awaiting dispatch |
| MOB5054 | 999.00 | 999.00 |  | Awaiting dispatch |
| MOB5064 | 2298.00 | 2298.00 |  | Awaiting dispatch |
| MOB5065 | 2998.00 | 2498.00 |  | Awaiting dispatch |
| MOB5066 | 3447.00 | 3447.00 |  | Order is DELIVERED but has no delivery record |

Showing 10 of 54. Full list: `reconciliation/paid_without_delivery.csv`.

## PAYMENT_WITHOUT_ORDER

| reference | order_amount | paid_amount | difference | detail |
|---|---|---|---|---|
| MOB9998 |  | 1998.00 |  | PAY90002 SUCCESS |
| WEB9997 |  | 2997.00 |  | PAY90003 SUCCESS |
| WEB9999 |  | 999.00 |  | PAY90001 SUCCESS |
