from database import cur

TYPE = {
    "RING": "RNG",
    "CHAIN": "CHN",
    "BANGLE": "BNG",
    "NECKLACE": "NCK",
    "EARRING": "EAR"
}

MATERIAL = {
    "GOLD": "GLD",
    "SILVER": "SLV",
    "PLATINUM": "PLT"
}

def generate_code(jtype, material, purity, design, size):
    prefix = f"{TYPE[jtype]}-{MATERIAL[material]}-{purity}-{design[:3].upper()}-{size}"
    cur.execute(
        "SELECT COUNT(*) FROM jewellery_items WHERE item_code LIKE %s",
        (prefix + "%",)
    )
    serial = cur.fetchone()[0] + 1
    return f"{prefix}-{str(serial).zfill(4)}"
