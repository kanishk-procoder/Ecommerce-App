from datetime import date
from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DATA_DIR = BASE_DIR / "data" / "raw"
CLEANED_DATA_DIR = BASE_DIR / "data" / "cleaned"
BILLS_PATH = RAW_DATA_DIR / "bills.csv"
BILL_ITEMS_PATH = RAW_DATA_DIR / "bill_items.csv"
ORDERS_PATH = RAW_DATA_DIR / "orders.csv"
CUSTOMERS_PATH = RAW_DATA_DIR / "customers.csv"
RAW_PRODUCTS_PATH = RAW_DATA_DIR / "products.csv"
CLEANED_PRODUCTS_PATH = CLEANED_DATA_DIR / "products.csv"
CLEANED_ORDERS_PATH = CLEANED_DATA_DIR / "orders.csv"


def _ensure_csv(path, columns):
    if not path.exists():
        pd.DataFrame(columns=columns).to_csv(path, index=False)


def _next_id(frame, column):
    if frame.empty:
        return 1
    return int(frame[column].max()) + 1


def ensure_billing_files():
    _ensure_csv(
        BILLS_PATH,
        [
            "bill_id",
            "user_id",
            "customer_name",
            "customer_phone",
            "customer_email",
            "bill_date",
            "subtotal",
            "tax",
            "grand_total",
        ],
    )
    _ensure_csv(
        BILL_ITEMS_PATH,
        ["bill_id", "product_id", "product_name", "quantity", "unit_price", "line_total"],
    )
    _ensure_csv(
        CUSTOMERS_PATH,
        ["user_id", "customer_name", "customer_phone", "customer_email", "last_bill_date"],
    )


def _update_product_stock(product_ids_and_quantities):
    for path in [RAW_PRODUCTS_PATH, CLEANED_PRODUCTS_PATH]:
        products = pd.read_csv(path)

        for product_id, quantity in product_ids_and_quantities.items():
            product_mask = products["product_id"] == product_id
            if product_mask.any():
                current_stock = int(products.loc[product_mask, "stock"].iloc[0])
                products.loc[product_mask, "stock"] = max(current_stock - quantity, 0)

        products.to_csv(path, index=False)


def _upsert_customer(user_id, customer_name, customer_phone, customer_email):
    customers = pd.read_csv(CUSTOMERS_PATH)
    customer = {
        "user_id": user_id,
        "customer_name": customer_name,
        "customer_phone": customer_phone,
        "customer_email": customer_email,
        "last_bill_date": date.today().isoformat(),
    }

    if user_id and user_id in customers["user_id"].values:
        for column, value in customer.items():
            customers.loc[customers["user_id"] == user_id, column] = value
    else:
        customers = pd.concat([customers, pd.DataFrame([customer])], ignore_index=True)

    customers.to_csv(CUSTOMERS_PATH, index=False)


def create_bill(products, customer_name, user_id, items, customer_phone="", customer_email=""):
    ensure_billing_files()

    bills = pd.read_csv(BILLS_PATH)
    bill_items = pd.read_csv(BILL_ITEMS_PATH)
    orders = pd.read_csv(ORDERS_PATH)

    bill_id = _next_id(bills, "bill_id")
    next_order_id = _next_id(orders, "order_id")
    product_lookup = products.set_index("product_id").to_dict(orient="index")

    new_items = []
    new_orders = []

    for item in items:
        product_id = int(item["product_id"])
        quantity = int(item["quantity"])

        if product_id not in product_lookup or quantity <= 0:
            continue

        product = product_lookup[product_id]
        unit_price = float(product["price"])
        stock = int(product.get("stock", 0))

        if quantity > stock:
            raise ValueError(f"Only {stock} units available for {product['name']}.")

        line_total = round(unit_price * quantity, 2)

        new_items.append(
            {
                "bill_id": bill_id,
                "product_id": product_id,
                "product_name": product["name"],
                "quantity": quantity,
                "unit_price": unit_price,
                "line_total": line_total,
            }
        )
        new_orders.append(
            {
                "order_id": next_order_id,
                "user_id": user_id,
                "product_id": product_id,
                "quantity": quantity,
                "total_amount": line_total,
                "order_date": date.today().isoformat(),
            }
        )
        next_order_id += 1

    if not new_items:
        raise ValueError("Add at least one valid product to create a bill.")

    subtotal = round(sum(item["line_total"] for item in new_items), 2)
    tax = round(subtotal * 0.05, 2)
    grand_total = round(subtotal + tax, 2)

    new_bill = {
        "bill_id": bill_id,
        "user_id": user_id,
        "customer_name": customer_name,
        "customer_phone": customer_phone,
        "customer_email": customer_email,
        "bill_date": date.today().isoformat(),
        "subtotal": subtotal,
        "tax": tax,
        "grand_total": grand_total,
    }

    bills = pd.concat([bills, pd.DataFrame([new_bill])], ignore_index=True)
    bill_items = pd.concat([bill_items, pd.DataFrame(new_items)], ignore_index=True)
    orders = pd.concat([orders, pd.DataFrame(new_orders)], ignore_index=True)

    bills.to_csv(BILLS_PATH, index=False)
    bill_items.to_csv(BILL_ITEMS_PATH, index=False)
    orders.to_csv(ORDERS_PATH, index=False)
    _update_product_stock(
        {
            int(item["product_id"]): int(item["quantity"])
            for item in new_items
        }
    )
    _upsert_customer(user_id, customer_name, customer_phone, customer_email)

    return {
        "bill": new_bill,
        "items": new_items,
    }


def get_bills():
    ensure_billing_files()
    bills = pd.read_csv(BILLS_PATH)
    if bills.empty:
        return bills
    return bills.sort_values("bill_id", ascending=False)


def get_bill_detail(bill_id):
    ensure_billing_files()
    bills = pd.read_csv(BILLS_PATH)
    bill_items = pd.read_csv(BILL_ITEMS_PATH)

    selected_bill = bills[bills["bill_id"] == bill_id]
    if selected_bill.empty:
        return None

    return {
        "bill": selected_bill.iloc[0].to_dict(),
        "items": bill_items[bill_items["bill_id"] == bill_id].to_dict(orient="records"),
    }


def get_customers():
    ensure_billing_files()
    customers = pd.read_csv(CUSTOMERS_PATH)
    if customers.empty:
        return customers
    return customers.sort_values("last_bill_date", ascending=False)


def get_dashboard_stats():
    ensure_billing_files()
    bills = pd.read_csv(BILLS_PATH)
    orders = pd.read_csv(ORDERS_PATH)
    products = pd.read_csv(RAW_PRODUCTS_PATH)

    total_sales = float(bills["grand_total"].sum()) if not bills.empty else 0
    total_bills = len(bills)
    low_stock = products[products["stock"] <= 20].sort_values("stock").head(8)

    if orders.empty:
        top_products = pd.DataFrame()
    else:
        top_products = (
            orders.groupby("product_id")
            .agg(quantity_sold=("quantity", "sum"), revenue=("total_amount", "sum"))
            .reset_index()
            .merge(products[["product_id", "name", "category", "brand"]], on="product_id", how="left")
            .sort_values("quantity_sold", ascending=False)
            .head(8)
        )

    recent_bills = bills.sort_values("bill_id", ascending=False).head(8) if not bills.empty else bills

    return {
        "summary": {
            "total_sales": round(total_sales, 2),
            "total_bills": total_bills,
            "total_orders": len(orders),
            "low_stock_count": len(products[products["stock"] <= 20]),
        },
        "top_products": top_products,
        "low_stock": low_stock,
        "recent_bills": recent_bills,
    }


def sync_raw_to_cleaned():
    pd.read_csv(ORDERS_PATH).to_csv(CLEANED_ORDERS_PATH, index=False)
    pd.read_csv(RAW_PRODUCTS_PATH).to_csv(CLEANED_PRODUCTS_PATH, index=False)
