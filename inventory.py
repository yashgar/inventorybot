from database import cur, conn
from code_generator import generate_code

def buy_item(data, weight, qty, price, supplier, user):
    code = generate_code(**data)

    cur.execute("""
        INSERT INTO jewellery_items
        (item_code, jewellery_type, material, purity, design, size, weight, quantity)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
        ON CONFLICT (item_code)
        DO UPDATE SET quantity = jewellery_items.quantity + %s
    """, (
        code,
        data["jtype"],
        data["material"],
        data["purity"],
        data["design"],
        data["size"],
        weight,
        qty,
        qty
    ))

    cur.execute("""
        INSERT INTO inventory_transactions
        (item_code, transaction_type, quantity, price, counterparty, performed_by)
        VALUES (%s,'BUY',%s,%s,%s,%s)
    """, (code, qty, price, supplier, user))

    conn.commit()
    return code


def sell_item(code, qty, price, customer, user):
    cur.execute("SELECT quantity FROM jewellery_items WHERE item_code=%s", (code,))
    stock = cur.fetchone()

    if not stock or stock[0] < qty:
        return False

    cur.execute("""
        UPDATE jewellery_items
        SET quantity = quantity - %s
        WHERE item_code=%s
    """, (qty, code))

    cur.execute("""
        INSERT INTO inventory_transactions
        (item_code, transaction_type, quantity, price, counterparty, performed_by)
        VALUES (%s,'SELL',%s,%s,%s,%s)
    """, (code, -qty, price, customer, user))

    conn.commit()
    return True
