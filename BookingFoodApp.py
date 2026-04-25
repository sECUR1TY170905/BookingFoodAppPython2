# -*- coding: utf-8 -*-
import Tkinter as tk
import ttk
import tkMessageBox as messagebox
import unicodedata
import datetime
import json
import os
import io
import re
from collections import Counter

def remove_accents(s):
    """Bỏ dấu tiếng Việt, chuyển sang lowercase"""
    try:
        if not isinstance(s, unicode):
            s = s.decode("utf-8")
    except:
        pass
    s = unicodedata.normalize("NFD", s)
    s = s.encode("ascii", "ignore")
    return s.lower()


LOG_FILE = os.path.join(os.path.dirname(__file__), "system.log")
CURRENT_USER = (os.environ.get("USERNAME")
                or os.environ.get("USER")
                or "USER")
PHONE_REGEX = re.compile(r'^(0|\+84)(3|5|7|8|9)[0-9]{8}$')
VOUCHER_RATE = 0.05


def log_action(action, table="", detail=u"", user=None):
    """Append an action line to the system log."""
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    user = user or CURRENT_USER
    line = u"{time} | {user} | {action} | {table} | {detail}\n".format(
        time=timestamp, user=user, action=action, table=table or "-", detail=detail
    )
    try:
        with io.open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(line)
    except Exception:
        pass


def compute_order_stats():
    stats = {"orders": 0, "revenue": 0, "top_item": None}
    counter = Counter()
    if not os.path.exists(LOG_FILE):
        return stats

    try:
        with io.open(LOG_FILE, "r", encoding="utf-8") as f:
            for raw in f:
                parts = raw.strip().split(" | ", 4)
                if len(parts) != 5:
                    continue
                _, _, action, _, detail = parts
                if action != "ORDER_PAID":
                    continue
                stats["orders"] += 1
                try:
                    payload = json.loads(detail)
                except Exception:
                    payload = {}
                stats["revenue"] += payload.get("total", 0)
                for item in payload.get("items", []):
                    name = item.get("name")
                    qty = item.get("qty", 0)
                    if name:
                        counter[name] += qty
    except Exception:
        return stats

    if counter:
        name, qty = counter.most_common(1)[0]
        stats["top_item"] = u"%s (x%d)" % (name, qty)
    return stats


def get_user_top_items(user_key, limit=2):
    if not user_key or not os.path.exists(LOG_FILE):
        return []

    counter = Counter()
    try:
        with io.open(LOG_FILE, "r", encoding="utf-8") as f:
            for raw in f:
                parts = raw.strip().split(" | ", 4)
                if len(parts) != 5:
                    continue
                _, _, action, table, detail = parts
                if action != "ORDER_PAID" or table != user_key:
                    continue
                try:
                    payload = json.loads(detail)
                except Exception:
                    continue
                for item in payload.get("items", []):
                    name = item.get("name")
                    qty = item.get("qty", 0)
                    if name and qty:
                        counter[name] += qty
    except Exception:
        return []

    return [name for name, _ in counter.most_common(limit)]


def find_food_by_name(menu_data, name):
    for foods in menu_data.values():
        for item in foods:
            if item["name"] == name:
                return item
    return None


def get_user_visit_info(user_key):
    info = {"orders": 0, "vouchers_used": 0, "vouchers_available": 0}
    if not user_key or not os.path.exists(LOG_FILE):
        return info

    try:
        with io.open(LOG_FILE, "r", encoding="utf-8") as f:
            for raw in f:
                parts = raw.strip().split(" | ", 4)
                if len(parts) != 5:
                    continue
                _, _, action, table, detail = parts
                if table != user_key:
                    continue
                if action == "ORDER_PAID":
                    info["orders"] += 1
                elif action == "VOUCHER_REDEEM":
                    try:
                        data = json.loads(detail)
                    except Exception:
                        data = {}
                    info["vouchers_used"] += data.get("used", 0)
    except Exception:
        return info

    vouchers_earned = info["orders"]
    available = vouchers_earned - info["vouchers_used"]
    info["vouchers_available"] = available if available > 0 else 0
    return info


# ======================================================================
# MENU DATA (ĐÃ THÊM RẤT NHIỀU MÓN)
# ======================================================================
MENU_SEED = [
    # ----- Thịt Heo -----
    {'category': u'Thịt Heo', 'name': u'Cơm Thịt Rang Cháy Cạnh', 'price': 82000},
    {'category': u'Thịt Heo', 'name': u'Cơm Thịt Rang Cháy Tỏi', 'price': 82000},
    {'category': u'Thịt Heo', 'name': u'Cơm Thịt Heo Xào Hành Tây', 'price': 82000},
    {'category': u'Thịt Heo', 'name': u'Cơm Ba Chỉ Tóp Mỡ Sốt Cà Chua', 'price': 94000},
    {'category': u'Thịt Heo', 'name': u'Cơm Sườn Ram Mặn', 'price': 89000},
    {'category': u'Thịt Heo', 'name': u'Cơm Sườn Nướng Mật Ong', 'price': 99000},
    {'category': u'Thịt Heo', 'name': u'Cơm Thịt Heo Kho Tàu', 'price': 78000},

    # ----- Thịt Gà -----
    {'category': u'Thịt Gà', 'name': u'Cơm Gà Xào Sả Ớt', 'price': 82000},
    {'category': u'Thịt Gà', 'name': u'Cơm Gà Rang Gừng Lá Chanh', 'price': 82000},
    {'category': u'Thịt Gà', 'name': u'Cơm Gà Chiên Nước Mắm', 'price': 89000},
    {'category': u'Thịt Gà', 'name': u'Cơm Gà Sốt Me', 'price': 85000},
    {'category': u'Thịt Gà', 'name': u'Cơm Đùi Gà Quay Nguyên Cái', 'price': 120000},

    # ----- Thịt Bò -----
    {'category': u'Thịt Bò', 'name': u'Cơm Bò Sốt Tiêu Đen', 'price': 88000},
    {'category': u'Thịt Bò', 'name': u'Cơm Bò Lúc Lắc', 'price': 98000},
    {'category': u'Thịt Bò', 'name': u'Cơm Bò Xào Cần Tây', 'price': 93000},
    {'category': u'Thịt Bò', 'name': u'Bò Hầm Khoai Tây', 'price': 105000},

    # ----- Canh -----
    {'category': u'Canh Ăn Kèm', 'name': u'Canh Chua Thịt Bằm', 'price': 18000},
    {'category': u'Canh Ăn Kèm', 'name': u'Canh Tôm Bầu', 'price': 25000},
    {'category': u'Canh Ăn Kèm', 'name': u'Canh Sườn Khoai Mỡ', 'price': 30000},

    # ----- Cơm Rang -----
    {'category': u'Cơm Rang', 'name': u'Cơm Rang Chiên Than', 'price': 82000},
    {'category': u'Cơm Rang', 'name': u'Cơm Rang Đông Phương', 'price': 82000},
    {'category': u'Cơm Rang', 'name': u'Cơm Rang Hoàng Gia', 'price': 82000},
    {'category': u'Cơm Rang', 'name': u'Cơm Rang Thập Cẩm', 'price': 90000},
    {'category': u'Cơm Rang', 'name': u'Cơm Rang Trứng', 'price': 75000},

    # ----- Mỳ Ý -----
    {'category': u'Mỳ Ý', 'name': u'Mỳ Ý Sốt Bò Bằm', 'price': 88000},
    {'category': u'Mỳ Ý', 'name': u'Mỳ Ý Sốt Kem Gà', 'price': 95000},
    {'category': u'Mỳ Ý', 'name': u'Mỳ Ý Hải Sản', 'price': 110000},

    # ----- Mỳ Xào -----
    {'category': u'Mỳ Xào', 'name': u'Mỳ Xào Hoàng Kim', 'price': 95000},
    {'category': u'Mỳ Xào', 'name': u'Mỳ Xào Hải Sản', 'price': 99000},
    {'category': u'Mỳ Xào', 'name': u'Mỳ Xào Bò', 'price': 95000},

    # ----- Món Nhậu -----
    {'category': u'Món Nhậu', 'name': u'Trứng Non Cháy Tỏi Sa Tế', 'price': 88000},
    {'category': u'Món Nhậu', 'name': u'Chân Gà Rút Xương Tỏi Ớt', 'price': 70000},
    {'category': u'Món Nhậu', 'name': u'Phô Mai Que', 'price': 45000},
    {'category': u'Món Nhậu', 'name': u'Mực Chiên Nước Mắm', 'price': 115000},

    # ----- Đồ Ăn Vặt -----
    {'category': u'Đồ Ăn Vặt', 'name': u'Lạp Xưởng Hà Khẩu', 'price': 25000},
    {'category': u'Đồ Ăn Vặt', 'name': u'Khoai Tây Chiên', 'price': 30000},
    {'category': u'Đồ Ăn Vặt', 'name': u'Xúc Xích Đức', 'price': 40000},
    {'category': u'Đồ Ăn Vặt Lai Rai', 'name': u'Khô Bò Xé Sợi 200g', 'price': 125000},

    # ----- Trà Sữa -----
    {'category': u'Trà Sữa', 'name': u'Trà Sữa Đậm Vị Chocolate', 'price': 37000},
    {'category': u'Trà Sữa', 'name': u'Trà Sữa Trân Châu Đường Đen', 'price': 42000},
    {'category': u'Trà Sữa', 'name': u'Trà Sữa Matcha Kem Cheese', 'price': 45000},

    # ----- Sữa Chua -----
    {'category': u'Sữa Chua Uống', 'name': u'Sữa Chua Xoài', 'price': 45000},
    {'category': u'Sữa Chua Uống', 'name': u'Sữa Chua Việt Quất', 'price': 45000},
    {'category': u'Sữa Chua Uống', 'name': u'Sữa Chua Dưa Lưới', 'price': 45000},

    # ----- Đồ uống -----
    {'category': u'Đồ Uống', 'name': u'Trà Tắc', 'price': 20000},
    {'category': u'Đồ Uống', 'name': u'Coca Cola', 'price': 20000},
    {'category': u'Đồ Uống', 'name': u'Nước Suối', 'price': 15000},
]

FOOD_CATEGORY_ORDER = [
    u'Thịt Heo', u'Thịt Gà', u'Thịt Bò',
    u'Canh Ăn Kèm', u'Cơm Rang', u'Mỳ Ý', u'Mỳ Xào',
    u'Món Nhậu', u'Đồ Ăn Vặt Lai Rai', u'Đồ Ăn Vặt',
    u'Trà Sữa', u'Sữa Chua Uống', u'Đồ Uống'
]

def build_menu():
    menu = {}
    for it in MENU_SEED:
        cat = it["category"]
        menu.setdefault(cat, []).append(
            {"name": it["name"], "price": it["price"]}
        )
    return menu

# ======================================================================
# HỘP NHẬP SỐ SUẤT
# ======================================================================
def ask_quantity(master, default=1):
    top = tk.Toplevel(master)
    top.title(u"Số suất")
    top.transient(master)
    top.grab_set()

    tk.Label(top, text=u"Nhập số suất:", font=("Roboto", 11)).pack(padx=10, pady=5)

    var = tk.StringVar(value=str(default))
    entry = tk.Entry(top, textvariable=var, width=5, justify="center")
    entry.pack(pady=5)
    entry.focus_set()

    result = {"value": None}

    def on_ok():
        try:
            v = int(var.get())
            if v <= 0:
                raise ValueError
            result["value"] = v
            top.destroy()
        except:
            messagebox.showerror(u"Lỗi", u"Số suất phải là số nguyên dương!")

    ttk.Button(top, text=u"OK", command=on_ok).pack()

    top.update_idletasks()
    w = top.winfo_width()
    h = top.winfo_height()
    sw = top.winfo_screenwidth()
    sh = top.winfo_screenheight()
    x = (sw - w) // 2
    y = (sh - h) // 2
    top.geometry("+%d+%d" % (x, y))

    master.wait_window(top)
    return result["value"]


def ask_voucher_usage(master, available):
    top = tk.Toplevel(master)
    top.title(u"Đổi vé")
    top.transient(master)
    top.grab_set()

    percent = int(VOUCHER_RATE * 100)
    tk.Label(top, text=u"Bạn có %d vé (mỗi vé giảm %d%%).\nNhập số vé muốn dùng:" %
             (available, percent),
             font=("Roboto", 11), justify="center").pack(padx=10, pady=5)

    var = tk.StringVar(value=str(available))
    entry = tk.Entry(top, textvariable=var, width=5, justify="center")
    entry.pack(pady=5)
    entry.focus_set()

    result = {"value": None}

    def on_ok():
        try:
            v = int(var.get())
            if v < 0 or v > available:
                raise ValueError
            result["value"] = v
            top.destroy()
        except:
            messagebox.showerror(u"Lỗi", u"Số vé phải từ 0 đến %d" % available)

    ttk.Button(top, text=u"OK", command=on_ok).pack()

    top.update_idletasks()
    w = top.winfo_width()
    h = top.winfo_height()
    sw = top.winfo_screenwidth()
    sh = top.winfo_screenheight()
    x = (sw - w) // 2
    y = (sh - h) // 2
    top.geometry("+%d+%d" % (x, y))

    master.wait_window(top)
    return result["value"]

# ======================================================================
# NAV BAR
# ======================================================================
class NavBar(tk.Frame):
    def __init__(self, parent, app, back_command=None, title=u"", show_cart=True):
        tk.Frame.__init__(self, parent, bg="#112031", height=45)
        self.back = back_command
        self.app = app

        back_btn = tk.Label(
            self, text=u"Quay lại", fg="white",
            bg="#112031", font=("Roboto", 14, "bold"), cursor="hand2"
        )
        back_btn.place(x=10, y=10)
        back_btn.bind("<Button-1>", lambda e: self.back())

        tk.Label(
            self, text=title, fg="white",
            bg="#112031", font=("Roboto", 16, "bold")
        ).place(relx=0.5, rely=0.5, anchor="center")

        if show_cart:
            cart = tk.Label(
                self, text=u"Giỏ hàng", fg="white",
                bg="#112031", font=("Roboto", 14, "bold"),
                cursor="hand2"
            )
            cart.place(relx=1.0, x=-10, y=10, anchor="ne")
            cart.bind("<Button-1>", lambda e: app.show_frame(CartScreen))

# ======================================================================
# APP
# ======================================================================
class App(tk.Tk):
    def __init__(self):
        tk.Tk.__init__(self)
        self.title("HakyFood")
        self.geometry("800x600")
        self.resizable(False, False)

        self.banner = tk.Frame(self, bg="#0a192f")
        self.banner.place(relx=0.5, rely=0.07, anchor="center",
                          width=800, height=60)

        tk.Label(
            self.banner, text=u"HakyFood",
            bg="#0a192f", fg="white",
            font=("Roboto", 26, "bold")
        ).pack()

        self.container = tk.Frame(self, bg="#1b263b")
        self.container.place(relx=0.5, rely=0.55, anchor="center",
                             width=760, height=500)

        self.menu_data = build_menu()
        self.current_table = None
        self.cart = {}
        self.customer_name = None
        self.customer_phone = None
        self.first_visit = False
        self.vouchers_available = 0

        self.frames = {}
        for F in (
            LoginScreen, AdminLogin, MenuCategory, SearchScreen,
            CartScreen, BillPreview, PaymentScreen,
            StatsScreen
        ):
            frame = F(self.container, self)
            self.frames[F] = frame
            frame.place(relwidth=1, relheight=1)

        self.show_frame(LoginScreen)

    def show_frame(self, scr):
        self.frames[scr].tkraise()

# ======================================================================
# TẠO CARD
# ======================================================================
def create_card(parent):
    card = tk.Frame(parent, bg="#e5e5e5",
                    highlightthickness=1,
                    highlightbackground="#000")
    card.place(relx=0.5, rely=0.48, anchor="center",
               width=700, height=330)
    return card

# ======================================================================
# 1. ĐĂNG NHẬP
# ======================================================================
class LoginScreen(tk.Frame):
    def __init__(self, parent, app):
        tk.Frame.__init__(self, parent, bg="#1b263b")
        self.app = app

        card = create_card(self)
        tk.Label(card, text=u"Chào mừng đến với HakyFood!",
                 font=("Roboto", 18), bg="#e5e5e5").pack(pady=(15, 5))
        ttk.Label(card, text=u"Đăng nhập", font=("Roboto", 22, "bold")).pack(pady=10)

        tk.Label(card, text=u"Khách hàng", font=("Roboto", 15, "bold"),
                 bg="#e5e5e5").pack(pady=(5, 0))

        form = tk.Frame(card, bg="#e5e5e5")
        form.pack(pady=5)
        tk.Label(form, text=u"Tên:", bg="#e5e5e5").grid(row=0, column=0, sticky="e", padx=5, pady=2)
        tk.Label(form, text=u"SĐT:", bg="#e5e5e5").grid(row=1, column=0, sticky="e", padx=5, pady=2)

        self.customer_name = tk.StringVar()
        self.customer_phone = tk.StringVar()
        ttk.Entry(form, textvariable=self.customer_name, width=25).grid(row=0, column=1, pady=2)
        ttk.Entry(form, textvariable=self.customer_phone, width=25).grid(row=1, column=1, pady=2)

        ttk.Button(card, text=u"Bắt đầu gọi món",
                   command=self.customer_login).pack(pady=(0, 10))

        ttk.Separator(card, orient="horizontal").pack(fill="x", padx=40, pady=10)

        ttk.Button(card, text=u"Chuyển sang quyền quản trị",
                   command=lambda: app.show_frame(AdminLogin)).pack(pady=(0, 10))

    def customer_login(self):
        name = self.customer_name.get().strip()
        phone = self.customer_phone.get().strip()

        if not name or not phone:
            messagebox.showerror(u"Lỗi", u"Vui lòng nhập đủ tên và số điện thoại")
            return

        if not PHONE_REGEX.match(phone):
            messagebox.showerror(u"Lỗi", u"Số điện thoại không hợp lệ (ví dụ: 09..., +843...)")
            return

        visit_info = get_user_visit_info(phone)
        self.app.first_visit = (visit_info["orders"] == 0)
        self.app.vouchers_available = visit_info["vouchers_available"]

        self.app.customer_name = name
        self.app.customer_phone = phone
        self.app.current_table = phone
        self.app.cart.setdefault(phone, [])
        log_action("LOGIN_CUSTOMER", table=phone, detail=name)

        favorites = get_user_top_items(phone)
        if favorites:
            msg = u"Bạn thường gọi: %s – đặt lại không?" % ", ".join(favorites)
            if messagebox.askyesno(u"Gợi ý", msg):
                added = []
                cart = self.app.cart[phone]
                for fav in favorites:
                    food = find_food_by_name(self.app.menu_data, fav)
                    if not food:
                        continue
                    for c in cart:
                        if c["name"] == food["name"]:
                            c["qty"] += 1
                            break
                    else:
                        cart.append({"name": food["name"], "price": food["price"], "qty": 1})
                    log_action("ADD_ITEM", table=phone,
                               detail=u"%s x1 (gợi ý)" % food["name"])
                    added.append(food["name"])
                if added:
                    messagebox.showinfo(u"Gợi ý", u"Đã thêm: %s" % ", ".join(added))

        if self.app.first_visit:
            messagebox.showinfo(u"Ưu đãi", u"Chào mừng lần đầu! Bạn sẽ được giảm 10% hóa đơn.")
        elif self.app.vouchers_available > 0:
            percent = int(VOUCHER_RATE * 100)
            messagebox.showinfo(
                u"Tích điểm",
                u"Bạn đang có %d vé giảm giá (%d%%/vé). Có thể dùng ở bước thanh toán." %
                (self.app.vouchers_available, percent)
            )

        self.app.show_frame(MenuCategory)

        # admin login handled in AdminLogin screen

# ======================================================================
# 2. ADMIN LOGIN
# ======================================================================
class AdminLogin(tk.Frame):
    def __init__(self, parent, app):
        tk.Frame.__init__(self, parent, bg="#1b263b")
        self.app = app

        card = create_card(self)
        tk.Label(card, text=u"Đăng nhập quản trị",
                 font=("Roboto", 20, "bold"), bg="#e5e5e5").pack(pady=15)

        form = tk.Frame(card, bg="#e5e5e5")
        form.pack(pady=10)
        tk.Label(form, text=u"Tài khoản:", bg="#e5e5e5").grid(row=0, column=0, sticky="e", padx=5, pady=4)
        tk.Label(form, text=u"Mật khẩu:", bg="#e5e5e5").grid(row=1, column=0, sticky="e", padx=5, pady=4)

        self.user_var = tk.StringVar()
        self.pass_var = tk.StringVar()

        ttk.Entry(form, textvariable=self.user_var, width=25).grid(row=0, column=1, pady=4)
        ttk.Entry(form, textvariable=self.pass_var, width=25, show="*").grid(row=1, column=1, pady=4)

        ttk.Button(card, text=u"Đăng nhập",
                   command=self.login_admin).pack(pady=(5, 5))
        ttk.Button(card, text=u"Quay lại",
                   command=lambda: app.show_frame(LoginScreen)).pack()

    def login_admin(self):
        user = self.user_var.get().strip()
        password = self.pass_var.get().strip()

        if user != "admin" or password != "12345":
            messagebox.showerror(u"Lỗi", u"Tài khoản hoặc mật khẩu không đúng")
            self.clear_fields()
            return

        self.app.customer_name = None
        self.app.customer_phone = None
        self.app.current_table = None
        self.app.first_visit = False
        self.app.vouchers_available = 0
        log_action("LOGIN_ADMIN", detail=user)
        self.clear_fields()
        self.app.show_frame(StatsScreen)

    def clear_fields(self):
        self.user_var.set("")
        self.pass_var.set("")

    def tkraise(self):
        self.clear_fields()
        tk.Frame.tkraise(self)

# ======================================================================
# 3. DANH MỤC + MÓN + TÌM KIẾM
# ======================================================================
class MenuCategory(tk.Frame):
    def __init__(self, parent, app):
        tk.Frame.__init__(self, parent, bg="#1b263b")
        self.app = app

        self.nav = NavBar(self, app,
                          back_command=lambda: app.show_frame(LoginScreen),
                          title=u"Danh mục & món ăn",
                          show_cart=True)
        self.nav.pack(fill="x")

        self.card = create_card(self)

        # --- Search ---
        search_frame = tk.Frame(self.card, bg="#e5e5e5")
        search_frame.pack(fill="x", pady=5)

        tk.Label(search_frame, text=u"Tìm món:",
                 font=("Roboto", 13), bg="#e5e5e5").pack(side="left", padx=5)

        self.search_var = tk.StringVar()
        entry = ttk.Entry(search_frame, textvariable=self.search_var, width=25)
        entry.pack(side="left", padx=5)
        entry.bind("<KeyRelease>", self.search_food)

        ttk.Button(search_frame, text=u"Tìm",
                   command=self.search_food_btn).pack(side="left", padx=5)

        # --- Danh mục cuộn ngang ---
        self.category_container = tk.Frame(self.card, bg="#e5e5e5")
        self.category_container.pack(fill="x", pady=5)

        self.category_canvas = tk.Canvas(self.category_container, bg="#e5e5e5",
                                         highlightthickness=0, height=40)
        self.category_canvas.pack(side="top", fill="x", expand=True)

        self.category_scroll = ttk.Scrollbar(self.category_container,
                                             orient="horizontal",
                                             command=self.category_canvas.xview)
        self.category_scroll.pack(side="top", fill="x")
        self.category_canvas.configure(xscrollcommand=self.category_scroll.set)

        self.category_frame = tk.Frame(self.category_canvas, bg="#e5e5e5")
        self.category_canvas.create_window((0, 0), window=self.category_frame, anchor="nw")

        self.category_frame.bind(
            "<Configure>",
            lambda e: self.category_canvas.configure(scrollregion=self.category_canvas.bbox("all"))
        )

        # --- Buttons ---
        for cat in FOOD_CATEGORY_ORDER:
            if cat in self.app.menu_data:
                ttk.Button(self.category_frame, text=cat,
                           command=lambda c=cat: self.show_items(c)
                           ).pack(side="left", padx=5, pady=3)

        # --- List món cuộn dọc ---
        self.items_container = tk.Frame(self.card, bg="#e5e5e5")
        self.items_container.pack(fill="both", expand=True)

        self.items_canvas = tk.Canvas(self.items_container, bg="#e5e5e5", highlightthickness=0)
        self.items_canvas.pack(side="left", fill="both", expand=True)

        self.items_scroll = ttk.Scrollbar(self.items_container,
                                          orient="vertical",
                                          command=self.items_canvas.yview)
        self.items_scroll.pack(side="right", fill="y")
        self.items_canvas.configure(yscrollcommand=self.items_scroll.set)

        self.items_frame = tk.Frame(self.items_canvas, bg="#e5e5e5")
        self.items_window = self.items_canvas.create_window(
            (0, 0), window=self.items_frame, anchor="nw"
        )

        self.items_frame.bind("<Configure>",
                              lambda e: self.items_canvas.configure(
                                  scrollregion=self.items_canvas.bbox("all")
                              ))

        self.items_canvas.bind(
            "<Configure>",
            lambda e: self.items_canvas.itemconfig(
                self.items_window, width=e.width
            )
        )

    # ----------------------------
    def clear_items(self):
        for w in self.items_frame.winfo_children():
            w.destroy()

    def show_items(self, category):
        self.clear_items()
        for food in self.app.menu_data[category]:
            self.create_food_card(food)

    # ----------------------------
    # TÌM KIẾM
    # ----------------------------
    def search_food(self, event=None):
        self.show_search_result(self.search_var.get())

    def search_food_btn(self):
        self.show_search_result(self.search_var.get())

    def show_search_result(self, key):
        key = remove_accents(key.strip())
        self.clear_items()

        if not key:
            return

        result = []
        for foods in self.app.menu_data.values():
            for f in foods:
                name_clean = remove_accents(f["name"])
                if key in name_clean:
                    result.append(f)

        if not result:
            tk.Label(self.items_frame, text=u"Không tìm thấy món!",
                     fg="red", bg="#e5e5e5", font=("Roboto", 14)).pack(pady=20)
            return

        for food in result:
            self.create_food_card(food)

    # ----------------------------
    def create_food_card(self, food):
        card = tk.Frame(self.items_frame, bg="white",
                        highlightthickness=1, highlightbackground="black")
        card.pack(padx=10, pady=6, fill="x")

        tk.Label(card, text=food["name"],
                 font=("Roboto", 14, "bold"),
                 bg="white").pack(anchor="w", padx=10, pady=3)

        tk.Label(card, text=u"%sđ" % format(food["price"], ",d"),
                 font=("Roboto", 13), fg="green", bg="white"
                 ).pack(anchor="w", padx=10)

        ttk.Button(card, text=u"Thêm vào giỏ",
                   command=lambda f=food: self.add_to_cart(f)
                   ).pack(anchor="e", padx=10, pady=5)

    # ----------------------------
    def add_to_cart(self, food):
        qty = ask_quantity(self, default=1)
        if qty is None:
            return

        tb = self.app.current_table
        cart = self.app.cart[tb]

        for c in cart:
            if c["name"] == food["name"]:
                c["qty"] += qty
                break
        else:
            cart.append({"name": food["name"], "price": food["price"], "qty": qty})

        messagebox.showinfo("OK", u"Đã thêm %d suất vào giỏ" % qty)
        log_action("ADD_ITEM", table=tb,
                   detail=u"%s x%d" % (food["name"], qty))

# ======================================================================
# 3. SEARCH SCREEN (phụ)
# ======================================================================
class SearchScreen(tk.Frame):
    def __init__(self, parent, app):
        tk.Frame.__init__(self, parent, bg="#1b263b")
        self.app = app
        self.last = []

        NavBar(self, app,
               back_command=lambda: app.show_frame(MenuCategory),
               title=u"Tìm kiếm",
               show_cart=True).pack(fill="x")

        card = create_card(self)

        self.key = tk.StringVar()
        ttk.Entry(card, textvariable=self.key,
                  font=("Roboto", 16), width=20).pack(pady=10)

        ttk.Button(card, text=u"Tìm", command=self.search).pack()

        self.listbox = tk.Listbox(card, font=("Roboto", 14), height=8)
        self.listbox.pack(fill="x", padx=20, pady=10)

        ttk.Button(card, text=u"Thêm vào giỏ", command=self.add_to_cart).pack()

    def search(self):
        key = remove_accents(self.key.get().strip())
        self.last = []
        self.listbox.delete(0, tk.END)

        if not key:
            return

        for cat, items in self.app.menu_data.items():
            cat_clean = remove_accents(cat)
            for it in items:
                name_clean = remove_accents(it["name"])

                if key in name_clean or key in cat_clean:
                    self.last.append((cat, it))
                    txt = u"%s (%s) - %sđ" % (
                        it["name"], cat, format(it["price"], ",d")
                    )
                    self.listbox.insert(tk.END, txt)


    def add_to_cart(self):
        try:
            idx = self.listbox.curselection()[0]
        except:
            messagebox.showerror("Lỗi", u"Chọn món!")
            return

        _, it = self.last[idx]
        qty = ask_quantity(self, default=1)
        if qty is None:
            return

        tb = self.app.current_table
        cart = self.app.cart[tb]

        for c in cart:
            if c["name"] == it["name"]:
                c["qty"] += qty
                break
        else:
            cart.append({"name": it["name"], "price": it["price"], "qty": qty})

        messagebox.showinfo("OK", u"Đã thêm thành công!")
        log_action("ADD_ITEM", table=tb,
                   detail=u"%s x%d" % (it["name"], qty))

# ======================================================================
# 4. CART
# ======================================================================
class CartScreen(tk.Frame):
    def __init__(self, parent, app):
        tk.Frame.__init__(self, parent, bg="#1b263b")
        self.app = app

        NavBar(self, app,
               back_command=lambda: app.show_frame(MenuCategory),
               title=u"Giỏ hàng", show_cart=False).pack(fill="x")

        card = create_card(self)

        self.listbox = tk.Listbox(card, font=("Roboto", 14), height=8)
        self.listbox.pack(fill="x", padx=20, pady=10)

        ttk.Button(card, text=u"Đặt món",
                   command=lambda: self.app.show_frame(BillPreview)).pack()

    def tkraise(self):
        tk.Frame.tkraise(self)
        tb = self.app.current_table
        self.listbox.delete(0, tk.END)
        if not tb or tb not in self.app.cart:
            return

        for it in self.app.cart[tb]:
            self.listbox.insert(tk.END,
                                u"%s x%d = %sđ" %
                                (it["name"], it["qty"],
                                 format(it["qty"] * it["price"], ",d"))
                                )

# ======================================================================
# 5. BILL PREVIEW
# ======================================================================
class BillPreview(tk.Frame):
    def __init__(self, parent, app):
        tk.Frame.__init__(self, parent, bg="#1b263b")
        self.app = app

        NavBar(self, app,
               back_command=lambda: app.show_frame(CartScreen),
               title=u"Hóa đơn tạm", show_cart=False).pack(fill="x")

        card = create_card(self)
        self.listbox = tk.Listbox(card, font=("Roboto", 14), height=8)
        self.listbox.pack(fill="x", padx=20, pady=10)

        ttk.Button(card, text=u"Thanh toán",
                   command=lambda: self.app.show_frame(PaymentScreen)).pack()

    def tkraise(self):
        tk.Frame.tkraise(self)
        tb = self.app.current_table
        self.listbox.delete(0, tk.END)
        if not tb or tb not in self.app.cart:
            return
        total = 0

        for it in self.app.cart[tb]:
            self.listbox.insert(tk.END,
                                u"%s x%d = %sđ" %
                                (it["name"], it["qty"],
                                 format(it["qty"] * it["price"], ",d")))
            total += it["qty"] * it["price"]

        self.listbox.insert(tk.END, u"------------------------------")
        self.listbox.insert(tk.END, u"TỔNG: %sđ" % format(total, ",d"))

# ======================================================================
# 6. PAYMENT
# ======================================================================
class PaymentScreen(tk.Frame):
    def __init__(self, parent, app):
        tk.Frame.__init__(self, parent, bg="#1b263b")
        self.app = app

        NavBar(self, app,
               back_command=lambda: app.show_frame(BillPreview),
               title=u"Thanh toán", show_cart=False).pack(fill="x")

        card = create_card(self)
        tk.Label(card, text=u"Nhấn để hoàn tất thanh toán",
                 font=("Roboto", 18, "bold"),
                 bg="#e5e5e5").pack(pady=20)

        ttk.Button(card, text=u"Thanh toán",
                   command=self.pay).pack()

    def pay(self):
        tb = self.app.current_table
        if not tb or tb not in self.app.cart:
            messagebox.showerror(u"Lỗi", u"Không có đơn để thanh toán")
            return

        cart_items = self.app.cart.get(tb, [])
        subtotal = sum(it["qty"] * it["price"] for it in cart_items)
        discount_rate = 0.0
        vouchers_used = 0
        discount_note = None

        if self.app.first_visit:
            discount_rate = 0.10
            discount_note = u"Giảm 10% cho khách lần đầu"
        elif getattr(self.app, "vouchers_available", 0) > 0:
            use = ask_voucher_usage(self, self.app.vouchers_available)
            if use is None:
                return
            vouchers_used = use
            if use > 0:
                discount_rate = use * VOUCHER_RATE
                discount_note = u"Dùng %d vé" % use

        discount_amount = int(round(subtotal * discount_rate))
        total = subtotal - discount_amount
        if total < 0:
            total = 0

        payload = {
            "items": [
                {"name": it["name"], "qty": it["qty"], "price": it["price"]}
                for it in cart_items
            ],
            "subtotal": subtotal,
            "total": total,
            "discount_rate": discount_rate,
            "discount_amount": discount_amount,
            "vouchers_used": vouchers_used,
            "first_visit": self.app.first_visit
        }
        log_action("ORDER_PAID", table=tb or "-", detail=json.dumps(payload, ensure_ascii=False))

        if vouchers_used > 0:
            log_action("VOUCHER_REDEEM", table=tb or "-",
                       detail=json.dumps({"used": vouchers_used}, ensure_ascii=False))
            self.app.vouchers_available = max(self.app.vouchers_available - vouchers_used, 0)

        self.app.cart[tb] = []
        self.app.current_table = None
        self.app.customer_name = None
        self.app.customer_phone = None
        self.app.first_visit = False
        self.app.vouchers_available = 0

        if discount_note:
            messagebox.showinfo(u"Giảm giá", u"%s\nTiết kiệm: %sđ" %
                                (discount_note, format(discount_amount, ",d")))

        messagebox.showinfo("OK", u"Thanh toán thành công!")
        self.app.show_frame(LoginScreen)

# ======================================================================
# 7. STATS
# ======================================================================
class StatsScreen(tk.Frame):
    def __init__(self, parent, app):
        tk.Frame.__init__(self, parent, bg="#1b263b")
        self.app = app

        NavBar(self, app,
               back_command=lambda: app.show_frame(AdminLogin),
               title=u"Thống kê", show_cart=False).pack(fill="x")

        card = create_card(self)
        tk.Label(card, text=u"Tổng hợp từ nhật ký hệ thống",
                 font=("Roboto", 14, "bold"), bg="#e5e5e5").pack(pady=10)

        self.order_var = tk.StringVar(value="0")
        self.revenue_var = tk.StringVar(value="0đ")
        self.top_item_var = tk.StringVar(value=u"Không có dữ liệu")

        self._add_stat_row(card, u"Tổng số đơn:", self.order_var)
        self._add_stat_row(card, u"Tổng doanh thu:", self.revenue_var)
        self._add_stat_row(card, u"Món bán nhiều nhất:", self.top_item_var)

    def _add_stat_row(self, parent, label, var):
        row = tk.Frame(parent, bg="#e5e5e5")
        row.pack(fill="x", padx=20, pady=5)
        tk.Label(row, text=label, font=("Roboto", 13, "bold"),
                 bg="#e5e5e5").pack(side="left")
        tk.Label(row, textvariable=var, font=("Roboto", 13),
                 bg="#e5e5e5").pack(side="right")

    def tkraise(self):
        tk.Frame.tkraise(self)
        stats = compute_order_stats()
        self.order_var.set(str(stats["orders"]))
        revenue = stats["revenue"]
        self.revenue_var.set(u"%sđ" % (format(revenue, ",d") if revenue else "0"))
        self.top_item_var.set(stats["top_item"] or u"Không có dữ liệu")

# ======================================================================
# RUN
# ======================================================================
if __name__ == "__main__":
    app = App()
    app.mainloop()
