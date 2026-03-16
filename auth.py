from database import cur

def get_role(user_id):
    cur.execute(
        "SELECT role FROM users WHERE phone_number=%s",
        (str(user_id),)
    )
    row = cur.fetchone()
    return row[0] if row else None

def can_edit(user_id):
    return get_role(user_id) in ("ADMIN", "STAFF")
