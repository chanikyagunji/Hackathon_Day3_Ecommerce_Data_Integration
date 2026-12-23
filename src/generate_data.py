"""Generate SYNTHETIC source files with deliberately planted data problems.

The hackathon brief lists the columns but ships no data. Replace the files in
data/raw/ with real extracts (same column names) and the pipeline runs unchanged.
"""
import csv
import random
from datetime import date, timedelta

from src.common import INCREMENTAL, RAW, REFERENCE

SEED = 42
START, END = date(2026, 7, 1), date(2026, 12, 15)
FIRST = ["Aarav", "Vivaan", "Aditya", "Sai", "Arjun", "Ishaan", "Rohan", "Karthik", "Ananya", "Diya",
         "Saanvi", "Aadhya", "Meera", "Priya", "Sneha", "Kavya", "Rahul", "Nikhil", "Pooja", "Neha"]
LAST = ["Sharma", "Reddy", "Patel", "Iyer", "Nair", "Gupta", "Rao", "Singh", "Verma", "Das", "Menon", "Joshi"]
CITIES = ["Hyderabad", "Bengaluru", "Mumbai", "Delhi", "Chennai", "Pune", "Kolkata", "Ahmedabad"]
CATALOG = {
    "Electronics": [("Wireless Earbuds", "boAt", 1499), ("Smart Watch", "Noise", 2999),
                    ("Bluetooth Speaker", "JBL", 3499), ("Power Bank", "Mi", 1299),
                    ("USB-C Charger", "Anker", 999), ("Gaming Mouse", "Logitech", 1799)],
    "Fashion": [("Running Shoes", "Puma", 2799), ("Denim Jacket", "Levis", 2499), ("Cotton Kurta", "Biba", 1199),
                ("Sports T-Shirt", "Nike", 899), ("Leather Wallet", "Woodland", 799)],
    "Home & Kitchen": [("Mixer Grinder", "Prestige", 3299), ("Electric Kettle", "Pigeon", 749),
                       ("Non-stick Cookware Set", "Hawkins", 2199), ("LED Desk Lamp", "Philips", 1099),
                       ("Water Bottle", "Milton", 399)],
    "Books": [("Python Programming", "O'Reilly", 850), ("SQL Fundamentals", "Pearson", 620),
              ("Data Engineering Basics", "Packt", 990)],
    "Beauty": [("Face Wash", "Himalaya", 199), ("Sunscreen SPF50", "Lakme", 449),
               ("Hair Dryer", "Syska", 1149)],
}


def write(path, rows, columns):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def messy_date(rng, day):
    return day.strftime(rng.choice(["%Y-%m-%d", "%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y", "%d %b %Y"]))


def messy_mobile(rng, mobile):
    return rng.choice([mobile, mobile, f"+91 {mobile[:5]} {mobile[5:]}", f"91{mobile}",
                       f"0{mobile}", f"{mobile[:3]}-{mobile[3:6]}-{mobile[6:]}"])


def main():
    rng = random.Random(SEED)

    products, mapping = [], []
    number = 0
    for category, items in CATALOG.items():
        for name, brand, price in items:
            number += 1
            pid = f"PROD{100 + number}"
            products.append({"product_id": pid, "product_name": name, "category": category, "brand": brand,
                             "unit_price": price, "stock_quantity": rng.randint(30, 250)})
            mapping.append({"item_code": f"ITEM{500 + number}", "product_id": pid})
    for index in (0, 1, 6, 14):  # low-stock items that sell well
        products[index]["stock_quantity"] = rng.randint(3, 12)
    popularity = [6 if i in (0, 1, 6, 14) else rng.randint(1, 3) for i in range(len(products))]

    customers = []
    for i in range(1, 121):
        first, last = rng.choice(FIRST), rng.choice(LAST)
        customers.append({
            "customer_id": f"CUST{i:04d}", "customer_name": f"{first} {last}",
            "email": f"{first.lower()}.{last.lower()}{i}@example.com", "mobile_number": f"9{rng.randint(0, 999999999):09d}",
            "city": rng.choice(CITIES), "registration_date": date(2025, 1, 1) + timedelta(rng.randint(0, 500)),
        })
    master = []
    for c in customers:
        master.append(dict(c, mobile_number=messy_mobile(rng, c["mobile_number"]),
                           registration_date=messy_date(rng, c["registration_date"])))
    # Same person registered twice (different id, casing and mobile format).
    for i, original in enumerate(rng.sample(customers[:100], 6), start=1):
        master.append(dict(original, customer_id=f"CUST9{i:03d}", customer_name=original["customer_name"].upper(),
                           email=original["email"].upper(), mobile_number="+91" + original["mobile_number"],
                           registration_date=messy_date(rng, original["registration_date"])))
    # Two DIFFERENT people: same name, different contacts (must stay separate).
    master.append(dict(master[0], customer_id="CUST8001", email="another.person@example.com",
                       mobile_number="9000000001"))
    # Two DIFFERENT people sharing one phone (must not merge; needs review).
    master.append(dict(master[1], customer_id="CUST8002", customer_name="Lakshmi Pillai",
                       email="lakshmi.pillai@example.com"))
    master += [dict(master[5]), dict(master[9])]  # exact duplicate rows

    web, mobile, payments, deliveries = [], [], [], []
    web_no = mob_no = pay_no = del_no = 0
    days = (END - START).days

    def pick_product():
        return rng.choices(range(len(products)), weights=popularity)[0]

    for _ in range(520):
        channel = "web" if rng.random() < 0.55 else "app"
        day = START + timedelta(rng.randint(0, days))
        customer = rng.choice(customers[:70] if rng.random() < 0.5 else customers)
        status = rng.choices(["Delivered", "Shipped", "Pending", "Cancelled", "Returned"],
                             weights=[62, 12, 12, 9, 5])[0]
        lines = [pick_product()]
        if rng.random() < 0.08:
            lines.append((lines[0] + 1 + rng.randrange(len(products) - 1)) % len(products))
        total = 0
        if channel == "web":
            web_no += 1
            order_ref = f"WEB{1000 + web_no}"
        else:
            mob_no += 1
            order_ref = f"MOB{5000 + mob_no}"
        for p in lines:
            qty = rng.choices([1, 2, 3], weights=[75, 18, 7])[0]
            price = products[p]["unit_price"]
            total += qty * price
            if channel == "web":
                web.append({"website_order_id": order_ref, "customer_id": customer["customer_id"],
                            "product_id": products[p]["product_id"], "order_date": messy_date(rng, day),
                            "quantity": qty, "unit_price": price,
                            "order_status": rng.choice([status, status.upper(), status.lower()])})
            else:
                alias = {"Delivered": "Completed", "Cancelled": "Canceled"}.get(status, status)
                mobile.append({"mobile_order_id": order_ref, "customer_mobile": messy_mobile(rng, customer["mobile_number"]),
                               "item_code": mapping[p]["item_code"], "purchase_date": messy_date(rng, day),
                               "item_quantity": qty, "selling_price": rng.choice([price, f"₹{price:,}", f"{price}.00"]),
                               "status": alias})

        def add_payment(amount, state, offset=0):
            nonlocal pay_no
            pay_no += 1
            payments.append({"payment_id": f"PAY{pay_no:05d}", "order_reference": order_ref,
                             "payment_date": messy_date(rng, day + timedelta(offset)),
                             "payment_method": rng.choice(["UPI", "UPI", "Credit Card", "Debit Card", "Net Banking", "COD"]),
                             "payment_amount": amount, "payment_status": state})

        roll = rng.random()
        if status == "Cancelled":
            add_payment(total, "Success" if roll < 0.3 else "Failed")
        elif roll < 0.04:
            pass  # no payment record at all
        elif roll < 0.08:
            add_payment(total - rng.choice([100, 200, 500]) if total > 500 else total - 50, "Success")
        elif roll < 0.15:
            add_payment(total, "Failed")
            add_payment(total, "Success", 1)
        elif status == "Pending" and roll < 0.55:
            add_payment(total, "Failed" if roll < 0.35 else "Pending")
        else:
            add_payment(total, "Success")

        needs_delivery = status in ("Delivered", "Shipped", "Returned")
        cancelled_but_delivered = status == "Cancelled" and rng.random() < 0.12
        if (needs_delivery and rng.random() > 0.05) or cancelled_but_delivered:
            del_no += 1
            state = {"Delivered": "Delivered", "Shipped": "In Transit", "Returned": "Returned"}.get(status, "Delivered")
            dispatched = day + timedelta(rng.randint(1, 2))
            deliveries.append({"delivery_id": f"DEL{del_no:05d}", "order_reference": order_ref,
                               "courier_partner": rng.choice(["Delhivery", "BlueDart", "DTDC", "Ecom Express"]),
                               "dispatch_date": messy_date(rng, dispatched),
                               "delivery_date": messy_date(rng, dispatched + timedelta(rng.randint(1, 5))) if state != "In Transit" else "",
                               "delivery_status": state})

    # Planted problems
    web[3]["customer_id"] = ""
    web[7]["customer_id"] = "CUST7777"
    web[11]["product_id"] = "PROD999"
    mobile[4]["item_code"] = "ITEM999"
    mobile[8]["customer_mobile"] = "8123456780"
    mobile[12]["customer_mobile"] = "12345"
    web[15]["unit_price"] = "-499"
    web[19]["quantity"] = "0"
    mobile[16]["selling_price"] = "N/A"
    web += [dict(r) for r in rng.sample(web[30:], 8)]
    mobile += [dict(r) for r in rng.sample(mobile[30:], 6)]
    payments += [dict(r) for r in rng.sample(payments, 5)]
    deliveries += [dict(r) for r in rng.sample(deliveries, 4)]
    payments[20]["payment_amount"] = "-100"
    for i, ref in enumerate(["WEB9999", "MOB9998", "WEB9997"], start=1):
        payments.append({"payment_id": f"PAY9{i:04d}", "order_reference": ref, "payment_date": "2026-11-20",
                         "payment_method": "UPI", "payment_amount": 999 * i, "payment_status": "Success"})
    deliveries.append({"delivery_id": "DEL90001", "order_reference": "WEB9996", "courier_partner": "DTDC",
                       "dispatch_date": "2026-11-01", "delivery_date": "2026-11-04", "delivery_status": "Delivered"})

    cols = lambda rows: list(rows[0].keys())
    write(RAW / "website_orders.csv", web, cols(web))
    write(RAW / "mobile_orders.csv", mobile, cols(mobile))
    write(RAW / "customers.csv", master, cols(master))
    write(RAW / "products.csv", products, cols(products))
    write(RAW / "payments.csv", payments, cols(payments))
    write(RAW / "deliveries.csv", deliveries, cols(deliveries))
    write(REFERENCE / "product_mapping.csv", mapping, cols(mapping))

    # One "next hour" batch: 1 unchanged row, 1 changed order, 2 new orders with payments.
    batch = INCREMENTAL / "batch_01"
    pending = next(r for r in web if r["order_status"].lower() == "pending" and r["website_order_id"] > "WEB1030")
    new_web = {"website_order_id": "WEB2001", "customer_id": "CUST0004", "product_id": "PROD101",
               "order_date": "2026-12-16", "quantity": 1, "unit_price": 1499, "order_status": "Pending"}
    new_app = {"mobile_order_id": "MOB6001", "customer_mobile": "+91" + customers[4]["mobile_number"],
               "item_code": "ITEM502", "purchase_date": "16/12/2026", "item_quantity": 2,
               "selling_price": 2999, "status": "Pending"}
    write(batch / "website_orders.csv", [web[40], dict(pending, order_status="Shipped"), new_web], cols(web))
    write(batch / "mobile_orders.csv", [new_app], cols(mobile))
    write(batch / "payments.csv", [
        {"payment_id": "PAY80001", "order_reference": "WEB2001", "payment_date": "2026-12-16",
         "payment_method": "UPI", "payment_amount": 1499, "payment_status": "Success"},
        {"payment_id": "PAY80002", "order_reference": "MOB6001", "payment_date": "2026-12-16",
         "payment_method": "Credit Card", "payment_amount": 5998, "payment_status": "Success"}], cols(payments))
    print(f"Generated {len(web)} website rows, {len(mobile)} mobile rows, {len(master)} customers, "
          f"{len(payments)} payments, {len(deliveries)} deliveries (synthetic, seed={SEED})")


if __name__ == "__main__":
    main()
