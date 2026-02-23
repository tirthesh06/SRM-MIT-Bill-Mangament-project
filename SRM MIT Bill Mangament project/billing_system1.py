from tkinter import *
from tkinter import messagebox
from PIL import Image, ImageTk
import random
import qrcode
import os
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image as RLImage, Table, TableStyle, HRFlowable
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
import subprocess
import platform


class Bill_App:

    def __init__(self, root):
        self.root = root
        self.root.geometry("1350x700")
        self.root.title("MAEER's MIT College Billing System")

        # ================= BACKGROUND =================
        try:
            bg_img = Image.open("mit_background.jpg").resize((1350, 700), Image.LANCZOS)
            self.bg_photo = ImageTk.PhotoImage(bg_img)
            Label(self.root, image=self.bg_photo).place(x=0, y=0, relwidth=1, relheight=1)
        except:
            self.root.config(bg="#0A7CFF")

        # ================= TOP LOGO =================
        try:
            top_logo = Image.open("images.png").resize((120, 120), Image.LANCZOS)
            self.top_logo_photo = ImageTk.PhotoImage(top_logo)
            Label(self.root, image=self.top_logo_photo, bd=0).pack(pady=5)
        except:
            self.top_logo_photo = None

        Label(self.root,
              text="MAEER's MIT College of Railway Engineering and Research",
              font=("Arial Black", 14),
              bg="#6C3483", fg="white").pack(fill=X)

        Label(self.root,
              text="Industrial Estate No. 03 - Barshi, Dist. Solapur, Maharashtra",
              font=("Arial", 11),
              bg="#4A235A", fg="#E8DAEF").pack(fill=X)

        Label(self.root,
              text="🍽  SRMIT RESTAURANT  🍽",
              font=("Arial Black", 16),
              bg="#1A5276", fg="#F9E79F").pack(fill=X, pady=2)

        # ================= VARIABLES =================
        self.left_items = {
            "Samosa": (IntVar(), 10),
            "Paneer Tikka": (IntVar(), 50),
            "Palak Paneer": (IntVar(), 100),
            "Dosa": (IntVar(), 120),
            "Idli": (IntVar(), 30),
            "Vada": (IntVar(), 25),
        }

        self.middle_items = {
            "Rajma Chawal": (IntVar(), 90),
            "Chole Bhature": (IntVar(), 100),
            "Jeera Rice": (IntVar(), 70),
            "Dal Fry": (IntVar(), 80),
            "Veg Thali": (IntVar(), 150),
            "Paneer Butter Masala": (IntVar(), 140),
            "Aloo Paratha": (IntVar(), 60),
            "Plain Rice": (IntVar(), 40),
        }

        self.items = {**self.left_items, **self.middle_items}

        self.c_name = StringVar()
        self.phone = StringVar()
        self.bill_no = StringVar(value=str(random.randint(1000, 9999)))
        self.total_amount = 0

        # ---- Phone validation: only digits, max 10 ----
        def validate_phone(new_value):
            if new_value == "":
                return True
            if new_value.isdigit() and len(new_value) <= 10:
                return True
            return False

        vcmd = self.root.register(validate_phone)

        # ================= CUSTOMER FRAME =================
        customer_frame = LabelFrame(self.root, text="Customer Details",
                                    font=("Arial Black", 12),
                                    bg="#A569BD", fg="white", bd=10)
        customer_frame.place(x=0, y=185, relwidth=1)

        Label(customer_frame, text="Name", bg="#A569BD", fg="white").grid(row=0, column=0, padx=10)
        Entry(customer_frame, textvariable=self.c_name, width=25).grid(row=0, column=1)

        Label(customer_frame, text="Phone", bg="#A569BD", fg="white").grid(row=0, column=2, padx=10)
        # Phone: only digits allowed, max 10 digits
        Entry(customer_frame, textvariable=self.phone, width=25,
              validate="key", validatecommand=(vcmd, "%P")).grid(row=0, column=3)

        Label(customer_frame, text="Bill No", bg="#A569BD", fg="white").grid(row=0, column=4, padx=10)
        # Bill No: auto-generated, readonly (cannot be changed manually)
        Entry(customer_frame, textvariable=self.bill_no, width=20,
              state="readonly", readonlybackground="#D7BDE2").grid(row=0, column=5)

        # ================= LEFT MENU =================
        left_menu = LabelFrame(self.root, text="Menu",
                               font=("Arial Black", 12),
                               bg="#E5B4F3", fg="#6C3483", bd=10)
        left_menu.place(x=20, y=265, width=400, height=350)

        row = 0
        for item in self.left_items:
            Label(left_menu, text=item, bg="#E5B4F3").grid(row=row, column=0, pady=5)
            Entry(left_menu, textvariable=self.left_items[item][0], width=10).grid(row=row, column=1)
            row += 1

        # ================= MIDDLE MENU =================
        middle_menu = LabelFrame(self.root, text="More Items",
                                 font=("Arial Black", 12),
                                 bg="#E5B4F3", fg="#6C3483", bd=10)
        middle_menu.place(x=450, y=265, width=400, height=350)

        row = 0
        for item in self.middle_items:
            Label(middle_menu, text=item, bg="#E5B4F3").grid(row=row, column=0, pady=5)
            Entry(middle_menu, textvariable=self.middle_items[item][0], width=10).grid(row=row, column=1)
            row += 1

        # ================= BILL AREA =================
        bill_frame = Frame(self.root, bd=10, relief=GROOVE)
        bill_frame.place(x=900, y=265, width=430, height=350)

        Label(bill_frame, text="Bill Area",
              font=("Arial Black", 15),
              bd=7, relief=GROOVE).pack(fill=X)

        self.txtarea = Text(bill_frame, font=("Courier New", 10))
        self.txtarea.pack(fill=BOTH, expand=1)

        # Load logo for bill area
        try:
            bill_logo = Image.open("images.png").resize((80, 80))
            self.bill_logo_photo = ImageTk.PhotoImage(bill_logo)
        except:
            self.bill_logo_photo = None

        # ================= BUTTONS =================
        btn_cfg = dict(font=("Arial Black", 12), bg="#E5B4F3", cursor="hand2")

        Button(self.root, text="Generate Bill",
               command=self.generate_bill, **btn_cfg).place(x=430, y=635)

        Button(self.root, text="Print PDF",
               command=self.print_bill, **btn_cfg).place(x=630, y=635)

        Button(self.root, text="Clear",
               command=self.clear, **btn_cfg).place(x=830, y=635)

        Button(self.root, text="Exit",
               command=root.destroy, **btn_cfg).place(x=1020, y=635)

    # ================= GENERATE BILL =================
    def generate_bill(self):

        if self.c_name.get() == "" or self.phone.get() == "":
            messagebox.showerror("Error", "Enter Customer Details")
            return

        if len(self.phone.get()) != 10:
            messagebox.showerror("Error", "Phone number must be exactly 10 digits!")
            return

        self.txtarea.delete(1.0, END)
        total = 0

        # Logo centered at the top of bill area
        self.txtarea.tag_configure("center", justify="center")
        if self.bill_logo_photo:
            self.txtarea.insert(END, "\n")
            self.txtarea.image_create(END, image=self.bill_logo_photo)
            self.txtarea.insert(END, "\n")
            self.txtarea.tag_add("center", "1.0", "3.0")

        self.txtarea.insert(END, "MAEER's MIT College of Railway\n")
        self.txtarea.insert(END, "Engineering and Research\n")
        self.txtarea.insert(END, "Barshi, Dist. Solapur, Maharashtra\n")
        self.txtarea.insert(END, "======================================\n")
        self.txtarea.insert(END, "       SRMIT RESTAURANT\n")
        self.txtarea.insert(END, "======================================\n")
        self.txtarea.insert(END, f"Bill No : {self.bill_no.get()}\n")
        self.txtarea.insert(END, f"Customer: {self.c_name.get()}\n")
        self.txtarea.insert(END, f"Phone   : {self.phone.get()}\n")
        self.txtarea.insert(END, "--------------------------------------\n")
        self.txtarea.insert(END, f"{'Item':<22}{'Qty':>4}{'Amt':>8}\n")
        self.txtarea.insert(END, "--------------------------------------\n")

        for item, (var, price) in self.items.items():
            qty = var.get()
            if qty > 0:
                amount = qty * price
                total += amount
                self.txtarea.insert(END, f"{item:<22}{qty:>4}{amount:>8}\n")

        self.total_amount = total

        self.txtarea.insert(END, "--------------------------------------\n")
        self.txtarea.insert(END, f"{'TOTAL AMOUNT':<22}{'Rs':>4}{total:>8}\n")
        self.txtarea.insert(END, "======================================\n")

        # QR Code with UPI ID
        upi_url = f"upi://pay?pa=tirtheshgutte17@oksbi&pn=SRMIT+Restaurant&am={total}&cu=INR&tn=Bill+{self.bill_no.get()}"
        qr = qrcode.make(upi_url)
        qr.save("temp_qr.png")

        qr_img = Image.open("temp_qr.png").resize((120, 120))
        self.qr_photo = ImageTk.PhotoImage(qr_img)

        self.txtarea.insert(END, "   Scan & Pay via UPI:\n")
        self.txtarea.image_create(END, image=self.qr_photo)
        self.txtarea.insert(END, "\n  tirtheshgutte17@oksbi\n")
        self.txtarea.insert(END, "--------------------------------------\n")
        self.txtarea.insert(END, "======================================\n")
        self.txtarea.insert(END, "  Thank You for Visiting! Come Again!\n")
        self.txtarea.insert(END, "======================================\n")

    # ================= PRINT PDF =================
    def print_bill(self):

        if self.c_name.get() == "" or self.phone.get() == "":
            messagebox.showerror("Error", "Please Generate Bill First!")
            return

        pdf_filename = f"Bill_{self.bill_no.get()}.pdf"
        file = SimpleDocTemplate(
            pdf_filename,
            pagesize=A4,
            rightMargin=40, leftMargin=40,
            topMargin=40, bottomMargin=40
        )
        elements = []

        # ---- Styles ----
        styles = getSampleStyleSheet()

        style_title = ParagraphStyle('title', fontSize=16, alignment=TA_CENTER,
                                     fontName='Helvetica-Bold', textColor=colors.HexColor("#4A235A"),
                                     spaceAfter=4)
        style_sub = ParagraphStyle('sub', fontSize=11, alignment=TA_CENTER,
                                   fontName='Helvetica', textColor=colors.HexColor("#1A5276"),
                                   spaceAfter=2)
        style_rest = ParagraphStyle('rest', fontSize=14, alignment=TA_CENTER,
                                    fontName='Helvetica-Bold', textColor=colors.HexColor("#922B21"),
                                    spaceAfter=6)
        style_info = ParagraphStyle('info', fontSize=11, alignment=TA_CENTER,
                                    fontName='Helvetica', textColor=colors.black, spaceAfter=3)
        style_footer = ParagraphStyle('footer', fontSize=13, alignment=TA_CENTER,
                                      fontName='Helvetica-Bold', textColor=colors.HexColor("#1A5276"),
                                      spaceBefore=10, spaceAfter=6)

        # ---- Background (college photo) ----
        def add_background(canvas, doc):
            canvas.saveState()
            try:
                bg = Image.open("mit_background.jpg").resize((int(A4[0]), int(A4[1])), Image.LANCZOS)
                bg.save("_temp_bg.jpg")
                canvas.drawImage("_temp_bg.jpg", 0, 0, width=A4[0], height=A4[1])
                canvas.setFillColor(colors.Color(1, 1, 1, alpha=0.78))
                canvas.rect(0, 0, A4[0], A4[1], fill=1, stroke=0)
            except:
                pass
            canvas.restoreState()

        # ---- TOP LOGO ----
        try:
            logo_elem = RLImage("images.png", width=1.5*inch, height=1.5*inch)
            logo_elem.hAlign = 'CENTER'
            elements.append(logo_elem)
        except:
            pass

        elements.append(Spacer(1, 6))
        elements.append(Paragraph("MAEER's MIT College of Railway Engineering and Research", style_title))
        elements.append(Paragraph("Industrial Estate No. 03 - Barshi, Dist. Solapur, Maharashtra", style_sub))
        elements.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor("#6C3483")))
        elements.append(Spacer(1, 4))
        elements.append(Paragraph("🍽  SRMIT RESTAURANT  🍽", style_rest))
        elements.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor("#6C3483")))
        elements.append(Spacer(1, 10))

        # ---- BILL RECEIPT TITLE ----
        elements.append(Paragraph("<b>BILL RECEIPT</b>", style_title))
        elements.append(Spacer(1, 8))

        # ---- CUSTOMER DETAILS TABLE ----
        cust_data = [
            ["Customer Name:", self.c_name.get()],
            ["Phone Number:", self.phone.get()],
            ["Bill Number:", self.bill_no.get()],
        ]
        cust_table = Table(cust_data, colWidths=[2*inch, 4*inch])
        cust_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('TEXTCOLOR', (0, 0), (0, -1), colors.HexColor("#4A235A")),
            ('TEXTCOLOR', (1, 0), (1, -1), colors.black),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
        ]))
        elements.append(cust_table)
        elements.append(Spacer(1, 15))

        # ---- ITEMS TABLE ----
        header = [["#", "Item", "Qty", "Unit Price (Rs)", "Amount (Rs)"]]
        rows = []
        sno = 1
        for item, (var, price) in self.items.items():
            qty = var.get()
            if qty > 0:
                rows.append([str(sno), item, str(qty), str(price), str(qty * price)])
                sno += 1

        if rows:
            data = header + rows + [["", "TOTAL", "", "", f"Rs {self.total_amount}"]]
            col_widths = [0.4*inch, 2.5*inch, 0.8*inch, 1.5*inch, 1.3*inch]
            item_table = Table(data, colWidths=col_widths)
            item_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#6C3483")),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ('ROWBACKGROUNDS', (0, 1), (-1, -2), [colors.HexColor("#F5EEF8"), colors.white]),
                ('FONTNAME', (0, 1), (-1, -2), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -2), 11),
                ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor("#1A5276")),
                ('TEXTCOLOR', (0, -1), (-1, -1), colors.white),
                ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, -1), (-1, -1), 13),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#4A235A")),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ]))
            elements.append(item_table)

        elements.append(Spacer(1, 20))

        # ---- QR CODE ----
        upi_url = f"upi://pay?pa=tirtheshgutte17@oksbi&pn=SRMIT+Restaurant&am={self.total_amount}&cu=INR&tn=Bill+{self.bill_no.get()}"
        qr = qrcode.make(upi_url)
        qr.save("temp_qr.png")

        elements.append(Paragraph("<b>Scan QR Code to Pay via UPI</b>", style_info))
        elements.append(Spacer(1, 6))
        try:
            qr_img_elem = RLImage("temp_qr.png", width=1.8*inch, height=1.8*inch)
            qr_img_elem.hAlign = 'CENTER'
            elements.append(qr_img_elem)
        except:
            pass

        elements.append(Paragraph("UPI ID: <b>tirtheshgutte17@oksbi</b>", style_info))
        elements.append(Spacer(1, 15))
        elements.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor("#6C3483")))

        # ---- BOTTOM LOGO + COLLEGE NAME ----
        elements.append(Spacer(1, 8))
        try:
            logo_bottom = RLImage("images.png", width=1.2*inch, height=1.2*inch)
            logo_bottom.hAlign = 'CENTER'
            elements.append(logo_bottom)
        except:
            pass

        elements.append(Paragraph("MAEER's MIT College of Railway Engineering and Research", style_title))
        elements.append(Paragraph("Industrial Estate No. 03 - Barshi, Dist. Solapur, Maharashtra", style_sub))
        elements.append(Spacer(1, 10))
        elements.append(Paragraph("🙏  Thank You for Visiting! Come Again!  🙏", style_footer))
        elements.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor("#6C3483")))

        # ---- BUILD PDF with background ----
        file.build(elements, onFirstPage=add_background, onLaterPages=add_background)

        messagebox.showinfo("Success", f"✅ PDF Bill Generated: {pdf_filename}\n\nOpening PDF...")

        # Auto-open PDF
        try:
            if platform.system() == "Windows":
                os.startfile(pdf_filename)
            elif platform.system() == "Darwin":
                subprocess.run(["open", pdf_filename])
            else:
                subprocess.run(["xdg-open", pdf_filename])
        except:
            pass

    # ================= CLEAR =================
    def clear(self):
        for var, _ in self.items.values():
            var.set(0)
        self.c_name.set("")
        self.phone.set("")
        # Auto-generate a fresh bill number on every clear
        self.bill_no.set(str(random.randint(1000, 9999)))
        self.txtarea.delete(1.0, END)


if __name__ == "__main__":
    root = Tk()
    app = Bill_App(root)
    root.mainloop()