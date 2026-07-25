import os
from reportlab.lib.pagesizes import A5
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT

from utils.qr_utils import generate_qr

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BILLS_DIR = os.path.join(BASE_DIR, "static", "bills")


def build_bill_pdf(bill, customer, room, settings, bill_url):
    """
    bill, customer, room, settings: sqlite3.Row-like dicts
    Returns the relative path (under static/) to the generated PDF.
    """
    os.makedirs(BILLS_DIR, exist_ok=True)
    filename = f"{bill['bill_number']}.pdf"
    filepath = os.path.join(BILLS_DIR, filename)

    styles = getSampleStyleSheet()
    center_bold = ParagraphStyle("centerBold", parent=styles["Heading2"], alignment=TA_CENTER)
    center_small = ParagraphStyle("centerSmall", parent=styles["Normal"], alignment=TA_CENTER, fontSize=9)
    right_style = ParagraphStyle("right", parent=styles["Normal"], alignment=TA_RIGHT)
    normal = styles["Normal"]

    doc = SimpleDocTemplate(filepath, pagesize=A5,
                             leftMargin=10 * mm, rightMargin=10 * mm,
                             topMargin=8 * mm, bottomMargin=8 * mm)
    story = []

    # ---- Header: logo + hotel name ----
    if settings.get("logo_path") and os.path.exists(os.path.join(BASE_DIR, "static", settings["logo_path"])):
        try:
            story.append(Image(os.path.join(BASE_DIR, "static", settings["logo_path"]), width=25 * mm, height=25 * mm))
        except Exception:
            pass

    story.append(Paragraph(settings.get("hotel_name", "Hotel"), center_bold))
    story.append(Paragraph(settings.get("address", ""), center_small))
    if settings.get("gst_number"):
        story.append(Paragraph(f"GST: {settings['gst_number']}", center_small))
    if settings.get("phone"):
        story.append(Paragraph(f"Phone: {settings['phone']}", center_small))
    story.append(Spacer(1, 4 * mm))

    story.append(Paragraph(f"Bill No: {bill['bill_number']} &nbsp;&nbsp; Date: {bill['created_at']}", normal))
    story.append(Spacer(1, 2 * mm))

    # ---- Customer block (with photo) ----
    cust_photo = None
    if customer and customer.get("image_path"):
        img_full = os.path.join(BASE_DIR, "static", customer["image_path"])
        if os.path.exists(img_full):
            cust_photo = Image(img_full, width=25 * mm, height=25 * mm)

    cust_info = Paragraph(
        f"<b>Name:</b> {customer['name'] if customer else '-'}<br/>"
        f"<b>Phone:</b> {customer['phone'] if customer else '-'}<br/>"
        f"<b>Guests:</b> {customer['guests'] if customer else '-'}<br/>"
        f"<b>Vehicle:</b> {customer['vehicle_number'] if customer and customer['vehicle_number'] else '-'}",
        normal
    )
    cust_table = Table([[cust_photo if cust_photo else "", cust_info]], colWidths=[28 * mm, None])
    cust_table.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
    story.append(cust_table)
    story.append(Spacer(1, 3 * mm))

    # ---- Room details ----
    if room:
        story.append(Paragraph(
            f"<b>Room:</b> {room['room_number']} ({room['room_type']}) &nbsp; "
            f"<b>Check-in:</b> {customer['check_in'] if customer else '-'} &nbsp; "
            f"<b>Check-out:</b> {customer['check_out'] if customer else '-'}",
            normal
        ))
        story.append(Spacer(1, 2 * mm))

    # ---- Charges table ----
    rows = [["Description", "Amount (Rs.)"]]
    if bill["room_charge"]:
        rows.append(["Room Charge", f"{bill['room_charge']:.2f}"])
    if bill["food_charge"]:
        rows.append(["Food / Restaurant Bill", f"{bill['food_charge']:.2f}"])
    if bill["extra_bed"]:
        rows.append(["Extra Bed", f"{bill['extra_bed']:.2f}"])
    if bill["laundry"]:
        rows.append(["Laundry", f"{bill['laundry']:.2f}"])
    if bill["service_charge"]:
        rows.append(["Service Charge", f"{bill['service_charge']:.2f}"])
    if bill["parking"]:
        rows.append(["Parking", f"{bill['parking']:.2f}"])
    rows.append(["Subtotal", f"{bill['total_before_tax']:.2f}"])
    rows.append([f"GST ({bill['gst_percent']}%)", f"{bill['gst_amount']:.2f}"])
    if bill["discount"]:
        rows.append(["Discount", f"-{bill['discount']:.2f}"])
    rows.append(["Grand Total", f"{bill['grand_total']:.2f}"])
    rows.append(["Advance Paid", f"{bill['advance_paid']:.2f}"])
    rows.append(["Balance Due", f"{bill['balance']:.2f}"])

    charge_table = Table(rows, colWidths=[100 * mm, 40 * mm])
    charge_table.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(settings.get("theme_color", "#4f46e5"))),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, -3), (-1, -3), "Helvetica-Bold"),
        ("ALIGN", (1, 0), (1, -1), "RIGHT"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
    ]))
    story.append(charge_table)
    story.append(Spacer(1, 4 * mm))

    # ---- QR code (best-effort) ----
    qr_path = os.path.join(BILLS_DIR, f"{bill['bill_number']}_qr.png")
    if generate_qr(bill_url, qr_path):
        story.append(Image(qr_path, width=25 * mm, height=25 * mm))
    else:
        story.append(Paragraph(f"Scan/open bill: {bill_url}", center_small))

    story.append(Spacer(1, 3 * mm))
    story.append(Paragraph(settings.get("footer_text", "Thank you! Visit again."), center_small))

    doc.build(story)
    return os.path.join("bills", filename).replace("\\", "/")
