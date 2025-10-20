import base64
from io import BytesIO
from PIL import Image

def load_logo_b64(logo_b64: str) -> Image.Image | None:
    if not logo_b64:
        return None
    try:
        raw = base64.b64decode(logo_b64.split(",")[-1])
        return Image.open(BytesIO(raw)).convert("L")
    except Exception:
        return None

def print_header(p, header: dict):
    """
    header: { "title": "Mi Tienda", "subtitle": "CIF X, Calle 123", "logo_b64": "...", "align": "center" }
    """
    align = header.get("align", "center")
    if header.get("logo_b64"):
        logo_img = load_logo_b64(header["logo_b64"])
        if logo_img:
            # ancho razonable para térmica, la mayoría 384px; la librería ajusta
            p.set(align=align)
            p.image(logo_img, impl="bitImageRaster")
    if header.get("title"):
        p.set(align=align, text_type="B", width=2, height=2)
        p.text(header["title"] + "\n")
    if header.get("subtitle"):
        p.set(align=align, text_type="A", width=1, height=1)
        p.text(header["subtitle"] + "\n")
    p.text("\n")

def print_items(p, items: list, currency: str = "€", show_qty=True):
    """
    items: [{"name":"Café","qty":2,"price":1.20,"total":2.40}, ...]
    """
    # Formato columnas simples: 32–42 caracteres depende del modelo; usamos 42
    width = 42
    def line(name, right):
        name = (name[:width - len(right) - 1] + "…") if len(name) > (width - len(right) - 1) else name
        return name + " " * (width - len(name) - len(right)) + right + "\n"

    p.set(align="left", text_type="A")
    for it in items:
        qty = it.get("qty", 1)
        price = it.get("price", 0.0)
        total = it.get("total", qty * price)
        left = f"{qty} x {it.get('name')}" if show_qty else it.get("name", "")
        right = f"{total:,.2f}{currency}".replace(",", "X").replace(".", ",").replace("X", ".")
        p.text(line(left, right))

def print_totals(p, totals: dict, currency: str = "€"):
    """
    totals: {"subtotal":10.0, "tax":1.0, "total":11.0, "paid":11.0, "change":0.0}
    """
    width = 42
    def line(lbl, val):
        s = f"{val:,.2f}{currency}".replace(",", "X").replace(".", ",").replace("X", ".")
        lbl = lbl[:width-1]
        return lbl + " " * (width - len(lbl) - len(s)) + s + "\n"

    p.text("\n")
    if "subtotal" in totals:
        p.text(line("Subtotal", totals["subtotal"]))
    if "tax" in totals:
        p.text(line("Impuestos", totals["tax"]))
    p.set(text_type="B", width=2, height=2)
    if "total" in totals:
        p.text(line("TOTAL", totals["total"]))
    p.set(text_type="A", width=1, height=1)
    if "paid" in totals:
        p.text(line("Pagado", totals["paid"]))
    if "change" in totals:
        p.text(line("Cambio", totals["change"]))

def print_footer(p, footer: dict):
    """
    footer: {"text":"¡Gracias por su compra!","qr":"https://midominio.com/ticket/123","barcode":"123456"}
    """
    p.text("\n")
    if footer.get("text"):
        p.set(align="center")
        p.text(footer["text"] + "\n")
    if footer.get("qr"):
        p.set(align="center")
        p.qr(footer["qr"], size=4)
    if footer.get("barcode"):
        p.set(align="center")
        p.barcode(footer["barcode"], "CODE39", height=64, width=2, pos="BELOW", align_ct=True)
    p.text("\n")
