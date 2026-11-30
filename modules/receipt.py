from io import BytesIO
from textwrap import wrap

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


def create_receipt_pdf(order):
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    y = height - 55

    pdf.setFont("Helvetica-Bold", 22)
    pdf.drawString(50, y, "CHASE IT")
    y -= 30
    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(50, y, f"Receipt - Order #{order['order_id']}")
    y -= 22
    pdf.setFont("Helvetica", 10)
    pdf.drawString(50, y, f"Customer: {order['customer_name']} ({order['username']})")
    y -= 16
    if order.get("phone"):
        pdf.drawString(50, y, f"Phone: {order['phone']}")
        y -= 16
    if order.get("address"):
        lines = wrap(order["address"].replace("\n", ", "), 90)
        pdf.drawString(50, y, f"Deliver to: {lines[0]}")
        y -= 16
        for extra in lines[1:4]:
            pdf.drawString(88, y, extra)
            y -= 16
    pdf.drawString(50, y, f"Date: {order['date']}")
    y -= 30

    pdf.setFont("Helvetica-Bold", 10)
    pdf.drawString(50, y, "Product")
    pdf.drawString(300, y, "Qty")
    pdf.drawString(350, y, "Unit Price")
    pdf.drawString(455, y, "Total")
    y -= 15
    pdf.line(50, y, 545, y)
    y -= 20

    pdf.setFont("Helvetica", 10)
    for item in order["items"]:
        if y < 140:
            pdf.showPage()
            y = height - 60
            pdf.setFont("Helvetica", 10)
        pdf.drawString(50, y, item["name"][:38])
        pdf.drawRightString(325, y, str(item["quantity"]))
        pdf.drawRightString(425, y, f"{item['unit_price']:.2f}")
        pdf.drawRightString(545, y, f"{item['line_total']:.2f}")
        y -= 18

    y -= 10
    pdf.line(350, y, 545, y)
    y -= 22
    rows = [("Subtotal", order["subtotal"])]
    if order.get("discount_percent"):
        rows.append((f"Discount ({order['discount_percent']:g}%)", -order["discount_amount"]))
    if "delivery_fee" in order:
        rows.append(("Delivery fee", order["delivery_fee"]))
    elif order.get("tax_amount"):  # orders placed before delivery fees replaced tax
        rows.append((f"Tax ({order.get('tax_rate', 0) * 100:.0f}%)", order["tax_amount"]))
    rows.append(("Grand Total", order["total"]))
    for label, value in rows:
        pdf.setFont("Helvetica-Bold" if label == "Grand Total" else "Helvetica", 11)
        pdf.drawString(350, y, label)
        pdf.drawRightString(545, y, f"PKR {value:,.2f}")
        y -= 20

    pdf.setFont("Helvetica-Oblique", 9)
    pdf.drawString(50, 45, "Thank you for shopping with CHASE IT!")
    pdf.save()
    buffer.seek(0)
    return buffer.getvalue()
