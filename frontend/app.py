import flet as ft
import requests
from datetime import datetime

API_BASE = "http://192.168.1.124:8000"

# ── Colors ──────────────────────────────────────────────────
PRIMARY        = "#1B8A5A"
PRIMARY_DARK   = "#146645"
PRIMARY_LIGHT  = "#E8F5EE"
SUCCESS        = "#2ECC71"
WARNING        = "#F39C12"
DANGER         = "#E74C3C"
INFO           = "#3498DB"
PURPLE         = "#9B59B6"
ACCENT         = "#27AE60"
BG             = "#F4F9F6"
SURFACE        = "#FFFFFF"
TEXT_PRIMARY   = "#1A2E22"
TEXT_SECONDARY = "#5A7A68"
BORDER         = "#D5EAE0"

STATUS_COLOR = {
    "Pending":    WARNING,
    "Shipped":    INFO,
    "In Transit": PURPLE,
    "Delivered":  SUCCESS,
}
STATUS_LABEL_TH = {
    "Pending":    "รอดำเนินการ",
    "Shipped":    "จัดส่งแล้ว",
    "In Transit": "กำลังเดินทาง",
    "Delivered":  "ส่งสำเร็จ",
}
STATUS_ICON = {
    "Pending":    ft.Icons.SCHEDULE,
    "Shipped":    ft.Icons.LOCAL_SHIPPING,
    "In Transit": ft.Icons.MOVING,
    "Delivered":  ft.Icons.CHECK_CIRCLE,
}

current_user = {}
auth_token   = ""

# ── API ─────────────────────────────────────────────────────
def _h(): return {"Authorization": f"Bearer {auth_token}"}

def api_get(path):
    try:
        r = requests.get(f"{API_BASE}{path}", headers=_h(), timeout=8)
        return r.json() if r.ok else None
    except: return None

def api_post(path, data):
    try:
        r = requests.post(f"{API_BASE}{path}", json=data, headers=_h(), timeout=8)
        return r.json(), r.ok
    except Exception as e:
        return {"detail": str(e)}, False

def api_delete(path):
    try:
        r = requests.delete(f"{API_BASE}{path}", headers=_h(), timeout=8)
        return r.ok
    except: return False

def fmt_date(s):
    if not s: return "-"
    try:
        dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
        return dt.strftime("%d/%m/%y %H:%M")
    except: return s


# ── UI Helpers ───────────────────────────────────────────────
def snack(page, msg, error=False):
    page.snack_bar = ft.SnackBar(
        content=ft.Text(msg, color=SURFACE),
        bgcolor=DANGER if error else SUCCESS,
        duration=2500,
    )
    page.snack_bar.open = True
    page.update()

def status_pill(status):
    c = STATUS_COLOR.get(status, PRIMARY)
    return ft.Container(
        ft.Text(STATUS_LABEL_TH.get(status, status),
                color=SURFACE, size=10, weight=ft.FontWeight.W_600),
        bgcolor=c, border_radius=12,
        padding=ft.padding.symmetric(horizontal=8, vertical=3),
    )

def m_card(content, margin_bottom=10):
    return ft.Container(
        content=content,
        bgcolor=SURFACE,
        border_radius=16,
        padding=16,
        margin=ft.margin.only(bottom=margin_bottom),
        shadow=ft.BoxShadow(
            blur_radius=8, color="#10000000", offset=ft.Offset(0, 2)
        ),
    )

def m_field(label, hint="", password=False, ref=None, value=None):
    return ft.TextField(
        label=label, hint_text=hint,
        password=password, can_reveal_password=password,
        ref=ref, value=value,
        border_color="#E0E0E0",
        focused_border_color=PRIMARY,
        border_radius=12,
        bgcolor="#FAFAFA",
        cursor_color=PRIMARY,
        label_style=ft.TextStyle(color=TEXT_SECONDARY, size=13),
        text_size=14,
        content_padding=ft.Padding(left=14, right=14, top=12, bottom=12),
    )

def m_button(text, on_click, icon=None, color=PRIMARY, width=None):
    row_items = []
    if icon:
        row_items.append(ft.Icon(icon, color=SURFACE, size=16))
    row_items.append(ft.Text(text, color=SURFACE, weight=ft.FontWeight.W_600, size=14))
    return ft.FilledButton(
        content=ft.Row(row_items, spacing=6, tight=True),
        on_click=on_click, width=width,
        style=ft.ButtonStyle(
            bgcolor=color,
            shape=ft.RoundedRectangleBorder(radius=12),
            padding=ft.Padding(left=20, right=20, top=14, bottom=14),
        ),
    )

def icon_circle(icon, color, size=20, box=42):
    return ft.Container(
        ft.Icon(icon, color=SURFACE, size=size),
        width=box, height=box, border_radius=box//2,
        bgcolor=color, alignment=ft.Alignment(0, 0),
    )


# ── LOGIN PAGE ───────────────────────────────────────────────
def build_login_page(page, on_login, on_register):
    email_ref = ft.Ref[ft.TextField]()
    pass_ref  = ft.Ref[ft.TextField]()
    loading   = ft.ProgressRing(visible=False, color=PRIMARY, width=24, height=24)

    def do_login(e):
        global auth_token, current_user
        email = email_ref.current.value.strip()
        pwd   = pass_ref.current.value.strip()
        if not email or not pwd:
            snack(page, "กรุณากรอกข้อมูลให้ครบ", error=True); return
        loading.visible = True; page.update()
        data, ok = api_post("/auth/login", {"email": email, "password": pwd})
        loading.visible = False
        if ok:
            auth_token   = data["access_token"]
            current_user = data["user"]
            on_login()
        else:
            snack(page, data.get("detail", "เข้าสู่ระบบไม่สำเร็จ"), error=True)
        page.update()

    return ft.Container(
        expand=True, bgcolor=BG,
        content=ft.Column([
            # ── Header ──
            ft.Container(
                ft.Column([
                    ft.Container(
                        ft.Icon(ft.Icons.LOCAL_SHIPPING_ROUNDED, color=SURFACE, size=36),
                        width=72, height=72, border_radius=22,
                        bgcolor=PRIMARY, alignment=ft.Alignment(0, 0),
                        shadow=ft.BoxShadow(blur_radius=20, color="#551B8A5A", offset=ft.Offset(0, 8)),
                    ),
                    ft.Text("Parcel Tracker", size=24, weight=ft.FontWeight.BOLD, color=SURFACE),
                    ft.Text("ระบบติดตามพัสดุ", size=13, color="#CCFFFFFF"),
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=10),
                bgcolor=PRIMARY,
                padding=ft.Padding(left=24, right=24, top=60, bottom=36),
                alignment=ft.Alignment(0, 0),
                border_radius=ft.BorderRadius(top_left=0, top_right=0, bottom_left=32, bottom_right=32),
            ),
            # ── Form Card ──
            ft.Container(
                ft.Column([
                    ft.Text("เข้าสู่ระบบ", size=20, weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY),
                    ft.Divider(height=4, color="transparent"),
                    m_field("อีเมล", "your@email.com", ref=email_ref),
                    m_field("รหัสผ่าน", "••••••••", password=True, ref=pass_ref),
                    ft.Container(loading, alignment=ft.Alignment(0, 0)),
                    m_button("เข้าสู่ระบบ", do_login, ft.Icons.LOGIN, width=999),
                    ft.Row([
                        ft.Text("ยังไม่มีบัญชี?", size=13, color=TEXT_SECONDARY),
                        ft.TextButton("สมัครสมาชิก",
                            on_click=lambda e: on_register(),
                            style=ft.ButtonStyle(color=PRIMARY)),
                    ], alignment=ft.MainAxisAlignment.CENTER),
                ], spacing=12),
                bgcolor=SURFACE,
                border_radius=20,
                padding=24,
                margin=ft.Margin(left=20, right=20, top=0, bottom=0),
                shadow=ft.BoxShadow(blur_radius=16, color="#15000000", offset=ft.Offset(0, 4)),
            ),
        ], spacing=0, scroll=ft.ScrollMode.AUTO),
    )


# ── REGISTER PAGE ────────────────────────────────────────────
def build_register_page(page, on_done, on_back):
    uname_ref = ft.Ref[ft.TextField]()
    email_ref = ft.Ref[ft.TextField]()
    name_ref  = ft.Ref[ft.TextField]()
    phone_ref = ft.Ref[ft.TextField]()
    pass_ref  = ft.Ref[ft.TextField]()
    loading   = ft.ProgressRing(visible=False, color=PRIMARY, width=24, height=24)

    def do_reg(e):
        global auth_token, current_user
        body = {
            "username":  uname_ref.current.value.strip(),
            "email":     email_ref.current.value.strip(),
            "password":  pass_ref.current.value.strip(),
            "full_name": name_ref.current.value.strip() or None,
            "phone":     phone_ref.current.value.strip() or None,
        }
        if not body["username"] or not body["email"] or not body["password"]:
            snack(page, "กรุณากรอกข้อมูลที่จำเป็น (*)", error=True); return
        loading.visible = True; page.update()
        data, ok = api_post("/auth/register", body)
        if ok:
            ld, lok = api_post("/auth/login", {"email": body["email"], "password": body["password"]})
            loading.visible = False
            if lok:
                auth_token   = ld["access_token"]
                current_user = ld["user"]
                on_done()
            else:
                on_back()
        else:
            loading.visible = False
            snack(page, data.get("detail", "สมัครไม่สำเร็จ"), error=True)
        page.update()

    return ft.Container(
        expand=True, bgcolor=BG,
        content=ft.Column([
            ft.Container(
                ft.Column([
                    ft.Row([
                        ft.IconButton(ft.Icons.ARROW_BACK_IOS_ROUNDED,
                            icon_color=SURFACE, on_click=lambda e: on_back()),
                        ft.Text("สมัครสมาชิก", size=18, weight=ft.FontWeight.BOLD, color=SURFACE),
                    ], spacing=4),
                    ft.Text("สร้างบัญชีใหม่", size=13, color="#CCFFFFFF"),
                ], spacing=4),
                bgcolor=PRIMARY,
                padding=ft.padding.only(top=52, bottom=28, left=16, right=24),
                border_radius=ft.border_radius.only(bottom_left=32, bottom_right=32),
            ),
            ft.Container(
                ft.Column([
                    m_field("ชื่อผู้ใช้ (Username)*", "เช่น john_doe", ref=uname_ref),
                    m_field("ชื่อ-นามสกุล", "เช่น สมชาย ใจดี", ref=name_ref),
                    m_field("อีเมล*", "your@email.com", ref=email_ref),
                    m_field("เบอร์โทร", "เช่น 0812345678", ref=phone_ref),
                    m_field("รหัสผ่าน*", "อย่างน้อย 6 ตัวอักษร", password=True, ref=pass_ref),
                    ft.Container(loading, alignment=ft.Alignment(0, 0)),
                    m_button("สมัครสมาชิก", do_reg, ft.Icons.PERSON_ADD, width=999),
                ], spacing=12, scroll=ft.ScrollMode.AUTO),
                bgcolor=SURFACE,
                border_radius=20,
                padding=24,
                margin=ft.Margin(left=20, right=20, top=0, bottom=0),
                shadow=ft.BoxShadow(blur_radius=16, color="#15000000", offset=ft.Offset(0, 4)),
            ),
        ], spacing=0, scroll=ft.ScrollMode.AUTO),
    )


# ── DASHBOARD ────────────────────────────────────────────────
def build_dashboard(page):
    body = ft.Column(spacing=12, scroll=ft.ScrollMode.AUTO, expand=True)
    ring = ft.ProgressRing(visible=False, color=PRIMARY, width=26, height=26)

    def load():
        ring.visible = True; page.update()
        data = api_get("/dashboard")
        ring.visible = False
        if not data:
            body.controls = [ft.Text("โหลดไม่สำเร็จ", color=DANGER)]
            page.update(); return

        name = current_user.get("full_name") or current_user.get("username", "")
        body.controls = [
            # Greeting strip
            ft.Container(
                ft.Column([
                    ft.Text(f"สวัสดี, {name} 👋", size=18, weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY),
                    ft.Text("สรุปสถานะพัสดุของคุณ", size=12, color=TEXT_SECONDARY),
                ], spacing=4),
                bgcolor=SURFACE, border_radius=16, padding=16,
                shadow=ft.BoxShadow(blur_radius=8, color="#10000000", offset=ft.Offset(0, 2)),
            ),
            # 2-column stat grid
            ft.Row([
                _stat_tile("พัสดุทั้งหมด", data["total_parcels"],
                           ft.Icons.INVENTORY_2, PRIMARY, expand=True),
                _stat_tile("ส่งสำเร็จ", data["delivered"],
                           ft.Icons.CHECK_CIRCLE, SUCCESS, expand=True),
            ], spacing=10),
            ft.Row([
                _stat_tile("กำลังเดินทาง", data["in_transit"],
                           ft.Icons.MOVING, PURPLE, expand=True),
                _stat_tile("รอดำเนินการ", data["pending"],
                           ft.Icons.SCHEDULE, WARNING, expand=True),
            ], spacing=10),
            ft.Row([
                _stat_tile("รายการซื้อ", data["total_purchases"],
                           ft.Icons.RECEIPT_LONG, INFO, expand=True),
                _stat_tile(f"ยอดรวม (฿)", f"{float(data['total_spent']):,.0f}",
                           ft.Icons.PAYMENTS, PRIMARY_DARK, expand=True),
            ], spacing=10),
            # Status legend
            ft.Container(
                ft.Column([
                    ft.Text("คำอธิบายสถานะ", size=13, weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY),
                    ft.Divider(height=8, color=BORDER),
                    ft.Row([_legend(k, v) for k, v in STATUS_COLOR.items()],
                           wrap=True, spacing=8, run_spacing=6),
                ], spacing=8),
                bgcolor=SURFACE, border_radius=16, padding=16,
                shadow=ft.BoxShadow(blur_radius=8, color="#10000000", offset=ft.Offset(0, 2)),
            ),
        ]
        page.update()

    return ft.Column([ring, body], spacing=8, expand=True), load


def _stat_tile(label, value, icon, color, expand=False):
    c = ft.Container(
        ft.Column([
            icon_circle(icon, color, size=18, box=36),
            ft.Text(str(value), size=22, weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY),
            ft.Text(label, size=11, color=TEXT_SECONDARY),
        ], spacing=6, horizontal_alignment=ft.CrossAxisAlignment.START),
        bgcolor=SURFACE, border_radius=16, padding=14,
        shadow=ft.BoxShadow(blur_radius=8, color="#10000000", offset=ft.Offset(0, 2)),
    )
    if expand:
        c.expand = True
    return c


def _legend(label, color):
    return ft.Row([
        ft.Container(width=10, height=10, bgcolor=color, border_radius=3),
        ft.Text(STATUS_LABEL_TH.get(label, label), size=11, color=TEXT_SECONDARY),
    ], spacing=5, tight=True)


# ── PARCELS ──────────────────────────────────────────────────
def build_parcels(page):
    body = ft.Column(spacing=10, scroll=ft.ScrollMode.AUTO, expand=True)
    ring = ft.ProgressRing(visible=False, color=PRIMARY, width=26, height=26)

    def load():
        ring.visible = True; page.update()
        data = api_get("/parcels")
        ring.visible = False
        if data is None:
            body.controls = [ft.Text("โหลดไม่สำเร็จ", color=DANGER)]
        elif not data:
            body.controls = [_empty("ยังไม่มีพัสดุ", "กดปุ่ม + เพื่อเพิ่มพัสดุ")]
        else:
            body.controls = [_parcel_card(p) for p in data]
        page.update()

    def _parcel_card(p):
        st = p.get("status", "Pending")
        clr = STATUS_COLOR.get(st, PRIMARY)
        return ft.Container(
            ft.Column([
                # Top row: tracking + badge
                ft.Row([
                    ft.Container(
                        ft.Icon(STATUS_ICON.get(st, ft.Icons.INVENTORY_2),
                                color=SURFACE, size=18),
                        width=38, height=38, border_radius=12,
                        bgcolor=clr, alignment=ft.Alignment(0, 0),
                    ),
                    ft.Column([
                        ft.Text(p["tracking_no"], size=14,
                                weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY),
                        ft.Text(p.get("carrier", "-"), size=12, color=TEXT_SECONDARY),
                    ], spacing=1, expand=True),
                    status_pill(st),
                ], spacing=10, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                ft.Divider(height=10, color=BORDER),
                # Detail row
                ft.Row([
                    ft.Column([
                        ft.Text("ผู้รับ", size=10, color=TEXT_SECONDARY),
                        ft.Text(p.get("receiver_name") or "-", size=12, color=TEXT_PRIMARY),
                    ], spacing=1, expand=True),
                    ft.Column([
                        ft.Text("ปลายทาง", size=10, color=TEXT_SECONDARY),
                        ft.Text(p.get("destination") or "-", size=12, color=TEXT_PRIMARY),
                    ], spacing=1, expand=True),
                ], spacing=8),
                ft.Text(fmt_date(p.get("created_at")), size=10, color=TEXT_SECONDARY),
                ft.Divider(height=10, color=BORDER),
                # Buttons
                ft.Row([
                    ft.Container(
                        ft.Row([
                            ft.Icon(ft.Icons.REFRESH_ROUNDED, size=14, color=SURFACE),
                            ft.Text("อัปเดต", size=12, color=SURFACE, weight=ft.FontWeight.W_600),
                        ], spacing=4, tight=True),
                        bgcolor=ACCENT, border_radius=10,
                        padding=ft.padding.symmetric(horizontal=14, vertical=8),
                        on_click=lambda e, pid=p["id"]: do_advance(pid),
                    ),
                    ft.Container(
                        ft.Row([
                            ft.Icon(ft.Icons.DELETE_OUTLINE, size=14, color=DANGER),
                            ft.Text("ลบ", size=12, color=DANGER, weight=ft.FontWeight.W_600),
                        ], spacing=4, tight=True),
                        border=ft.border.all(1, DANGER),
                        border_radius=10,
                        padding=ft.padding.symmetric(horizontal=14, vertical=8),
                        on_click=lambda e, pid=p["id"]: do_delete(pid),
                    ),
                ], spacing=8),
            ], spacing=6),
            bgcolor=SURFACE, border_radius=16, padding=14,
            shadow=ft.BoxShadow(blur_radius=8, color="#10000000", offset=ft.Offset(0, 2)),
        )

    def do_advance(pid):
        d, ok = api_post(f"/parcels/{pid}/advance-status", {})
        if ok: snack(page, f"สถานะ → '{d['status']}' ✅"); load()
        else:  snack(page, "อัปเดตไม่สำเร็จ", error=True)

    def do_delete(pid):
        if api_delete(f"/parcels/{pid}"): snack(page, "ลบสำเร็จ"); load()
        else: snack(page, "ลบไม่สำเร็จ", error=True)

    def open_add(e):
        f_track = m_field("เลขพัสดุ*", "เช่น TH123456789")
        f_carr  = m_field("ขนส่ง*", "เช่น Flash, Kerry")
        f_desc  = m_field("รายละเอียด")
        f_send  = m_field("ผู้ส่ง")
        f_recv  = m_field("ผู้รับ")
        f_orig  = m_field("ต้นทาง")
        f_dest  = m_field("ปลายทาง")

        dlg = ft.AlertDialog(
            title=ft.Text("เพิ่มพัสดุ", weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY),
            content=ft.Column([
                f_track, f_carr, f_desc, f_send, f_recv, f_orig, f_dest
            ], spacing=10, width=320, scroll=ft.ScrollMode.AUTO, height=380),
            actions=[
                ft.TextButton("ยกเลิก", on_click=lambda e: _close(dlg, page)),
                m_button("บันทึก", lambda e: do_save(dlg, f_track, f_carr, f_desc, f_send, f_recv, f_orig, f_dest), ft.Icons.SAVE),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        page.overlay.append(dlg); dlg.open = True; page.update()

    def do_save(dlg, f_track, f_carr, f_desc, f_send, f_recv, f_orig, f_dest):
        body_d = {
            "tracking_no":  f_track.value.strip() if f_track.value else "",
            "carrier":      f_carr.value.strip() if f_carr.value else "",
            "description":  f_desc.value.strip() if f_desc.value else None,
            "sender_name":  f_send.value.strip() if f_send.value else None,
            "receiver_name":f_recv.value.strip() if f_recv.value else None,
            "origin":       f_orig.value.strip() if f_orig.value else None,
            "destination":  f_dest.value.strip() if f_dest.value else None,
        }
        if not body_d["tracking_no"] or not body_d["carrier"]:
            snack(page, "กรุณากรอกเลขพัสดุและขนส่ง", error=True); return
        d, ok = api_post("/parcels", body_d)
        _close(dlg, page)
        if ok: snack(page, "เพิ่มพัสดุสำเร็จ! 📦"); load()
        else: snack(page, d.get("detail", "ไม่สำเร็จ"), error=True)

    ui = ft.Column([
        ft.Row([
            ft.Text("พัสดุของฉัน", size=18, weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY),
            ft.IconButton(ft.Icons.ADD_CIRCLE_ROUNDED,
                         icon_color=PRIMARY, icon_size=30, on_click=open_add),
        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        ring, body,
    ], spacing=10, expand=True)
    return ui, load


# ── PURCHASES ────────────────────────────────────────────────
def build_purchases(page):
    body = ft.Column(spacing=10, scroll=ft.ScrollMode.AUTO, expand=True)
    ring = ft.ProgressRing(visible=False, color=PRIMARY, width=26, height=26)

    def load():
        ring.visible = True; page.update()
        data = api_get("/purchases")
        ring.visible = False
        if data is None:
            body.controls = [ft.Text("โหลดไม่สำเร็จ", color=DANGER)]
        elif not data:
            body.controls = [_empty("ยังไม่มีประวัติการซื้อ", "กดปุ่ม + เพื่อเพิ่มรายการ")]
        else:
            body.controls = [_purchase_card(p) for p in data]
        page.update()

    def _purchase_card(p):
        parcel = p.get("parcel")
        return ft.Container(
            ft.Column([
                ft.Row([
                    ft.Container(
                        ft.Icon(ft.Icons.SHOPPING_BAG_ROUNDED, color=SURFACE, size=20),
                        width=44, height=44, border_radius=14,
                        bgcolor=ACCENT, alignment=ft.Alignment(0, 0),
                    ),
                    ft.Column([
                        ft.Text(p["item_name"], size=14, weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY),
                        ft.Text(p.get("shop_name") or "-", size=12, color=TEXT_SECONDARY),
                        ft.Row([
                            ft.Icon(ft.Icons.QR_CODE_SCANNER, size=11, color=TEXT_SECONDARY),
                            ft.Text(parcel["tracking_no"] if parcel else "ไม่ระบุพัสดุ",
                                    size=11, color=PRIMARY if parcel else TEXT_SECONDARY),
                        ], spacing=4),
                    ], expand=True, spacing=3),
                    ft.Column([
                        ft.Text(f"฿{float(p['amount']):,.0f}", size=15,
                                weight=ft.FontWeight.BOLD, color=PRIMARY),
                        ft.Text(f"×{p['quantity']}", size=11, color=TEXT_SECONDARY),
                    ], horizontal_alignment=ft.CrossAxisAlignment.END, spacing=2),
                ], spacing=10, vertical_alignment=ft.CrossAxisAlignment.CENTER),
                ft.Divider(height=1, color=BORDER),
                ft.Row([
                    ft.Text(fmt_date(p.get("purchase_date")), size=10, color=TEXT_SECONDARY, expand=True),
                    ft.IconButton(ft.Icons.EDIT_OUTLINED, icon_size=16, icon_color=TEXT_SECONDARY,
                                 on_click=lambda e: open_edit(p)),
                    ft.IconButton(ft.Icons.DELETE_OUTLINE, icon_size=16, icon_color=DANGER,
                                 on_click=lambda e: do_delete(p["id"])),
                ], spacing=4, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            ], spacing=8),
            bgcolor=SURFACE, border_radius=16, padding=14,
            shadow=ft.BoxShadow(blur_radius=8, color="#10000000", offset=ft.Offset(0, 2)),
        )

    def do_delete(pid):
        try:
            r = requests.delete(f"{API_BASE}/purchases/{pid}", headers=_h(), timeout=8)
            if r.ok: snack(page, "ลบรายการสำเร็จ"); load()
            else: snack(page, "ลบไม่สำเร็จ", error=True)
        except: snack(page, "เกิดข้อผิดพลาด", error=True)

    def open_add(e):
        _open_dialog()

    def open_edit(p):
        _open_dialog(p)

    def _open_dialog(p=None):
        is_edit = p is not None
        
        # สร้างฟิลด์ต่างๆ ตรงๆ
        f_item = m_field("ชื่อสินค้า*", value=p["item_name"] if is_edit else "")
        f_amt  = m_field("ราคา (฿)*", value=str(p["amount"]) if is_edit else "")
        f_qty  = m_field("จำนวน", value=str(p["quantity"]) if is_edit else "1")
        f_shop = m_field("ชื่อร้าน", value=(p.get("shop_name") or "") if is_edit else "")
        f_desc = m_field("รายละเอียด", value=(p.get("item_description") or "") if is_edit else "")
        
        parcels = api_get("/parcels") or []
        parcel_dd = ft.Dropdown(
            label="ผูกกับพัสดุ (ถ้ามี)",
            hint_text="เลือกเลขพัสดุที่เกี่ยวข้อง",
            border_color="#E0E0E0",
            focused_border_color=PRIMARY,
            border_radius=12,
            bgcolor="#FAFAFA",
            label_style=ft.TextStyle(color=TEXT_SECONDARY, size=13),
            text_size=13,
            options=[ft.dropdown.Option(key="", text="— ไม่ระบุพัสดุ —")] + [
                ft.dropdown.Option(key=str(px["id"]), text=f"{px['tracking_no']} ({px.get('carrier', '-')})")
                for px in parcels
            ],
            value=str(p["parcel_id"]) if (is_edit and p.get("parcel_id")) else "",
        )

        dlg = ft.AlertDialog(
            title=ft.Text("แก้ไขรายการ" if is_edit else "เพิ่มรายการซื้อ", weight=ft.FontWeight.BOLD),
            content=ft.Column([
                f_item, f_amt, f_qty, f_shop, f_desc, parcel_dd,
            ], spacing=10, width=320, scroll=ft.ScrollMode.AUTO, height=420),
            actions=[
                ft.TextButton("ยกเลิก", on_click=lambda e: _close(dlg, page)),
                m_button("บันทึก", lambda e: _save(dlg, f_item, f_amt, f_qty, f_shop, f_desc, parcel_dd, p["id"] if is_edit else None), ft.Icons.SAVE),
            ],
        )
        page.overlay.append(dlg); dlg.open = True; page.update()

    def _save(dlg, f_item, f_amt, f_qty, f_shop, f_desc, parcel_dd, pid=None):
        try:
            amt_val = f_amt.value.strip()
            qty_val = f_qty.value.strip() or "1"
            amt = float(amt_val)
            qty = int(qty_val)
        except: snack(page, "ราคาหรือจำนวนไม่ถูกต้อง", error=True); return

        item_name = f_item.value.strip()
        if not item_name: snack(page, "กรุณากรอกชื่อสินค้า", error=True); return

        body = {
            "item_name": item_name,
            "amount": amt,
            "quantity": qty,
            "shop_name": f_shop.value.strip() or None,
            "item_description": f_desc.value.strip() or None,
            "parcel_id": int(parcel_dd.value) if parcel_dd.value else None,
        }
        
        path = f"/purchases/{pid}" if pid else "/purchases"
        method = requests.put if pid else requests.post
        
        try:
            r = method(f"{API_BASE}{path}", json=body, headers=_h(), timeout=8)
            if r.ok:
                snack(page, "บันทึกสำเร็จ ✅"); _close(dlg, page); load()
            else:
                snack(page, r.json().get("detail", "ไม่สำเร็จ"), error=True)
        except: snack(page, "เกิดข้อผิดพลาด", error=True)

    ui = ft.Column([
        ft.Row([
            ft.Text("ประวัติการซื้อ", size=18, weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY),
            ft.IconButton(ft.Icons.ADD_CIRCLE_ROUNDED,
                         icon_color=PRIMARY, icon_size=30, on_click=open_add),
        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        ring, body,
    ], spacing=10, expand=True)
    return ui, load


# ── HELPERS ──────────────────────────────────────────────────
def _empty(title, subtitle):
    return ft.Container(
        ft.Column([
            ft.Icon(ft.Icons.INBOX_ROUNDED, size=56, color=BORDER),
            ft.Text(title, size=15, color=TEXT_SECONDARY),
            ft.Text(subtitle, size=12, color=TEXT_SECONDARY),
        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=8),
        alignment=ft.Alignment(0, 0), padding=40,
    )

def _close(dlg, page):
    dlg.open = False; page.update()


# ── MAIN ─────────────────────────────────────────────────────
def main(page: ft.Page):
    page.title        = "Parcel Tracker"
    page.bgcolor      = BG
    page.theme_mode   = ft.ThemeMode.LIGHT
    page.padding      = 0
    # Mobile window size
    page.window.width  = 400
    page.window.height = 820
    page.window.resizable = True

    auth_view   = ft.Container(expand=True, visible=True)
    app_view    = ft.Column(visible=False, expand=True, spacing=0)
    page_body   = ft.Container(expand=True, padding=ft.Padding(left=16, right=16, top=12, bottom=12))
    page_title  = ft.Text("", size=17, weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY)

    TAB_LABELS = ["หน้าหลัก", "พัสดุ", "ประวัติ"]
    TAB_ICONS  = [ft.Icons.HOME_ROUNDED, ft.Icons.INVENTORY_2_ROUNDED, ft.Icons.RECEIPT_LONG_ROUNDED]
    TAB_ICONS_UNSEL = [ft.Icons.HOME_OUTLINED, ft.Icons.INVENTORY_2_OUTLINED, ft.Icons.RECEIPT_LONG_OUTLINED]

    builders   = lambda: [build_dashboard, build_parcels, build_purchases]
    current_tab = [0]

    nav_bar = ft.NavigationBar(
        selected_index=0,
        bgcolor=SURFACE,
        indicator_color=PRIMARY_LIGHT,
        shadow_color="#20000000",
        destinations=[
            ft.NavigationBarDestination(
                icon=TAB_ICONS_UNSEL[i],
                selected_icon=TAB_ICONS[i],
                label=TAB_LABELS[i],
            ) for i in range(3)
        ],
        on_change=lambda e: go(e.control.selected_index),
    )

    def go(idx):
        current_tab[0] = idx
        page_title.value = TAB_LABELS[idx]
        ui, load_fn = builders()[idx](page)
        page_body.content = ui
        page.update()
        load_fn()

    def show_app():
        auth_view.visible = False
        app_view.visible  = True

        # AppBar
        appbar = ft.Container(
            ft.Row([
                ft.Row([
                    ft.Container(
                        ft.Icon(ft.Icons.LOCAL_SHIPPING_ROUNDED, color=SURFACE, size=16),
                        width=30, height=30, border_radius=9,
                        bgcolor=PRIMARY_DARK, alignment=ft.Alignment(0, 0),
                    ),
                    page_title,
                ], spacing=8),
                ft.PopupMenuButton(
                    content=ft.Row([
                        icon_circle(ft.Icons.PERSON, PRIMARY, size=14, box=30),
                    ]),
                    items=[
                        ft.PopupMenuItem(
                            content=ft.Row([
                                ft.Icon(ft.Icons.PERSON_OUTLINE, size=16, color=TEXT_SECONDARY),
                                ft.Text(current_user.get("username", ""), size=13, color=TEXT_PRIMARY),
                            ], spacing=8),
                        ),
                        ft.PopupMenuItem(),
                        ft.PopupMenuItem(
                            content=ft.Row([
                                ft.Icon(ft.Icons.LOGOUT_ROUNDED, size=16, color=DANGER),
                                ft.Text("ออกจากระบบ", size=13, color=DANGER),
                            ], spacing=8),
                            on_click=do_logout,
                        ),
                    ],
                ),
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            bgcolor=SURFACE,
            padding=ft.Padding(left=16, right=8, top=48, bottom=12),
            shadow=ft.BoxShadow(blur_radius=6, color="#0A000000", offset=ft.Offset(0, 2)),
        )

        app_view.controls = [appbar, page_body, nav_bar]
        page.update()
        go(0)

    def do_logout(e):
        global auth_token, current_user
        auth_token   = ""
        current_user = {}
        app_view.visible  = False
        auth_view.visible = True
        auth_view.content = build_login_page(page, show_app, show_reg)
        page.update()

    def show_reg():
        auth_view.content = build_register_page(page, show_app, show_login)
        page.update()

    def show_login():
        auth_view.content = build_login_page(page, show_app, show_reg)
        page.update()

    auth_view.content = build_login_page(page, show_app, show_reg)
    page.add(ft.Stack([auth_view, app_view], expand=True))


if __name__ == "__main__":
    ft.app(target=main, view=ft.AppView.WEB_BROWSER, host="0.0.0.0", port=8550)
