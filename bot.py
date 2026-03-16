from telegram import Update
from telegram.ext import (
    ApplicationBuilder, CommandHandler,
    ContextTypes
)
from datetime import datetime

from auth import can_edit
from inventory import buy_item, sell_item
from database import cur
from config import BOT_TOKEN


# ---------- START / HELP ----------

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await help_cmd(update, context)

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "💎 Jewellery Inventory Bot\n\n"
        "/buy <TYPE> <MATERIAL> <PURITY> <DESIGN> <SIZE> <WEIGHT> <QTY> <BUY_PRICE> <SUPPLIER>\n"
        "/sell <ITEM_CODE> <QTY> <SELL_PRICE> <CUSTOMER>\n"
        "/stock <ITEM_CODE>\n"
        "/transactions <ITEM_CODE>\n"
        "/history <ITEM_CODE|ALL> <FROM_DATE> <TO_DATE>\n\n"
        "Date format: YYYY-MM-DD"
    )


# ---------- BUY ----------

async def buy(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not can_edit(user_id):
        await update.message.reply_text("🚫 Not authorized")
        return

    args = context.args
    data = {
        "jtype": args[0],
        "material": args[1],
        "purity": args[2],
        "design": args[3],
        "size": args[4]
    }
    weight = float(args[5])
    qty = int(args[6])
    price = float(args[7])
    supplier = args[8]

    code = buy_item(data, weight, qty, price, supplier, str(user_id))
    await update.message.reply_text(f"✅ Item added\nCode: {code}")


# ---------- SELL ----------

async def sell(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not can_edit(user_id):
        await update.message.reply_text("🚫 Not authorized")
        return

    code = context.args[0]
    qty = int(context.args[1])
    price = float(context.args[2])
    customer = context.args[3]

    success = sell_item(code, qty, price, customer, str(user_id))
    await update.message.reply_text(
        "✅ Sold successfully" if success else "❌ Not enough stock"
    )


# ---------- STOCK ----------

async def stock(update: Update, context: ContextTypes.DEFAULT_TYPE):
    item_code = context.args[0]
    cur.execute("SELECT quantity FROM jewellery_items WHERE item_code=%s", (item_code,))
    row = cur.fetchone()

    if not row:
        await update.message.reply_text("❌ Item not found")
    else:
        await update.message.reply_text(f"📦 Stock: {row[0]}")


# ---------- TRANSACTIONS ----------

async def transactions(update: Update, context: ContextTypes.DEFAULT_TYPE):
    item_code = context.args[0]
    cur.execute("""
        SELECT transaction_type, quantity, price, counterparty, transaction_time
        FROM inventory_transactions
        WHERE item_code=%s
        ORDER BY transaction_time DESC
        LIMIT 10
    """, (item_code,))

    rows = cur.fetchall()
    msg = "📜 Last Transactions:\n\n"

    for t, q, p, c, tm in rows:
        msg += f"{tm:%d-%m %H:%M} | {t} | Qty:{abs(q)} | ₹{p} | {c}\n"

    await update.message.reply_text(msg)


# ---------- HISTORY ----------

async def history(update: Update, context: ContextTypes.DEFAULT_TYPE):
    item, start, end = context.args
    datetime.strptime(start, "%Y-%m-%d")
    datetime.strptime(end, "%Y-%m-%d")

    if item.upper() == "ALL":
        cur.execute("""
            SELECT item_code, transaction_type, quantity, price, counterparty, transaction_time
            FROM inventory_transactions
            WHERE transaction_time::date BETWEEN %s AND %s
        """, (start, end))
    else:
        cur.execute("""
            SELECT item_code, transaction_type, quantity, price, counterparty, transaction_time
            FROM inventory_transactions
            WHERE item_code=%s AND transaction_time::date BETWEEN %s AND %s
        """, (item, start, end))

    rows = cur.fetchall()
    msg = "📜 History:\n\n"

    for code, t, q, p, c, tm in rows:
        msg += f"{tm:%d-%m} | {code} | {t} | Qty:{abs(q)} | ₹{p}\n"

    await update.message.reply_text(msg[:4000])


# ---------- MAIN ----------

def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("buy", buy))
    app.add_handler(CommandHandler("sell", sell))
    app.add_handler(CommandHandler("stock", stock))
    app.add_handler(CommandHandler("transactions", transactions))
    app.add_handler(CommandHandler("history", history))

    print("🤖 Telegram Jewellery Inventory Bot running...")
    app.run_polling()

if __name__ == "__main__":
    main()
