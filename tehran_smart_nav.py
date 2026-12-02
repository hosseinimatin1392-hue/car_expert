"""
TEHRAN SMART NAV — Single-file desktop prototype
GUI: Tkinter | Map: TkinterMapView (OpenStreetMap) | Optional Neshan WebView launcher

Install:
    py -m pip install tkintermapview requests
Optional WebView:
    py -m pip install pywebview

Run:
    py tehran_smart_nav.py

Notes:
- The working map in this single-file prototype uses OpenStreetMap through TkinterMapView.
- Neshan Web Map requires a valid Web Map key and the current official SDK integration details.
  The app includes a safe configuration field and an optional Neshan website WebView window,
  but does not pretend that a key alone activates the Neshan SDK.
- Route preview uses the public OSRM demo endpoint when internet is available. It is for
  testing only, not a production SLA or guaranteed Tehran traffic-aware routing service.
- SOS is a confirmation/demo workflow only; it does not send emergency messages.
"""
import json
import math
import threading
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime

try:
    import requests
except ImportError:
    requests = None

try:
    import tkintermapview
except ImportError:
    tkintermapview = None

try:
    import webview
except ImportError:
    webview = None


APP_TITLE = "تهران هوشمند | سامانه مسیریابی"
TEHRAN = (35.6892, 51.3890)
CONFIG_FILE = "tehran_smart_nav_config.json"

COLORS = {
    "bg": "#0B1220", "panel": "#111C2E", "panel2": "#17243A",
    "line": "#2A3B56", "text": "#EDF4FF", "muted": "#91A1B8",
    "blue": "#4D8DFF", "blue2": "#2F6FE4", "green": "#43D6A0",
    "red": "#F06B73", "yellow": "#F2C66D", "map": "#E6ECEB"
}


class TehranSmartNav:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("1380x850")
        self.root.minsize(1050, 680)
        self.root.configure(bg=COLORS["bg"])

        self.origin = None
        self.destination = None
        self.travel_mode = tk.StringVar(value="driving")
        self.neshan_key = tk.StringVar()
        self.status = tk.StringVar(value="آماده | برای انتخاب مبدأ روی نقشه کلیک کنید")
        self.route_info = tk.StringVar(value="هنوز مسیری محاسبه نشده است.")
        self.markers = []
        self.route_line = None
        self.map_widget = None

        self._load_config()
        self._style()
        self._build_ui()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TCombobox", fieldbackground=COLORS["panel2"],
                        background=COLORS["panel2"], foreground=COLORS["text"])
        style.configure("Treeview", background=COLORS["panel2"],
                        fieldbackground=COLORS["panel2"], foreground=COLORS["text"],
                        rowheight=28, borderwidth=0)
        style.configure("Treeview.Heading", background="#20324D",
                        foreground=COLORS["text"], font=("Tahoma", 9, "bold"))

    def _load_config(self):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.neshan_key.set(data.get("neshan_web_key", ""))
        except (OSError, json.JSONDecodeError):
            pass

    def _save_config(self):
        data = {"neshan_web_key": self.neshan_key.get().strip()}
        try:
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            self._set_status("تنظیمات ذخیره شد.")
        except OSError as exc:
            messagebox.showerror("خطا", f"ذخیره تنظیمات انجام نشد:\n{exc}")

    def _build_ui(self):
        header = tk.Frame(self.root, bg="#0D1728", height=72)
        header.pack(fill="x")
        header.pack_propagate(False)

        brand = tk.Frame(header, bg="#0D1728")
        brand.pack(side="right", padx=22, pady=12)
        logo = tk.Label(brand, text="T", bg=COLORS["blue"], fg="white",
                        font=("Arial", 19, "bold"), width=2, height=1)
        logo.pack(side="right", padx=(0, 10))
        tk.Label(brand, text="تهران هوشمند", bg="#0D1728", fg=COLORS["text"],
                 font=("Tahoma", 15, "bold")).pack(side="right")
        tk.Label(header, text="SMART CITY NAVIGATION  •  DESKTOP MVP",
                 bg="#0D1728", fg="#8296B3", font=("Arial", 9, "bold")).pack(
                     side="left", padx=24)

        body = tk.Frame(self.root, bg=COLORS["bg"])
        body.pack(fill="both", expand=True, padx=14, pady=14)

        self.sidebar = tk.Frame(body, bg=COLORS["panel"], width=340,
                                highlightbackground=COLORS["line"], highlightthickness=1)
        self.sidebar.pack(side="right", fill="y", padx=(12, 0))
        self.sidebar.pack_propagate(False)

        map_panel = tk.Frame(body, bg=COLORS["panel"], highlightbackground=COLORS["line"],
                             highlightthickness=1)
        map_panel.pack(side="left", fill="both", expand=True)

        self._build_sidebar()
        self._build_map(map_panel)

        footer = tk.Frame(self.root, bg="#0D1728", height=30)
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)
        tk.Label(footer, textvariable=self.status, bg="#0D1728", fg="#A8B8CE",
                 font=("Tahoma", 9), anchor="e").pack(fill="both", padx=16)

    def _section(self, parent, title):
        tk.Label(parent, text=title, bg=COLORS["panel"], fg=COLORS["text"],
                 font=("Tahoma", 10, "bold"), anchor="e").pack(fill="x", padx=18, pady=(14, 8))

    def _button(self, parent, text, command, color=None, width=None):
        return tk.Button(parent, text=text, command=command,
                         bg=color or COLORS["blue2"], fg="white",
                         activebackground=COLORS["blue"], activeforeground="white",
                         relief="flat", bd=0, cursor="hand2",
                         font=("Tahoma", 9, "bold"), padx=12, pady=9, width=width)

    def _build_sidebar(self):
        tk.Label(self.sidebar, text="مسیریابی هوشمند", bg=COLORS["panel"],
                 fg=COLORS["text"], font=("Tahoma", 18, "bold"),
                 anchor="e").pack(fill="x", padx=18, pady=(22, 2))
        tk.Label(self.sidebar, text="مبدأ و مقصد را روی نقشه انتخاب کنید",
                 bg=COLORS["panel"], fg=COLORS["muted"],
                 font=("Tahoma", 9), anchor="e").pack(fill="x", padx=18, pady=(0, 8))

        self._section(self.sidebar, "نقاط سفر")
        self.origin_label = self._value_box(self.sidebar, "مبدأ", "انتخاب نشده", COLORS["blue"])
        self.dest_label = self._value_box(self.sidebar, "مقصد", "انتخاب نشده", COLORS["green"])

        row = tk.Frame(self.sidebar, bg=COLORS["panel"])
        row.pack(fill="x", padx=18, pady=7)
        self._button(row, "پاک کردن نقاط", self._clear_points, "#34445D").pack(
            side="right", fill="x", expand=True, padx=(4, 0))
        self._button(row, "جابه‌جایی", self._swap_points, "#34445D").pack(
            side="left", fill="x", expand=True, padx=(0, 4))

        self._section(self.sidebar, "شیوه سفر")
        modes = tk.Frame(self.sidebar, bg=COLORS["panel"])
        modes.pack(fill="x", padx=18)
        for label, value in [("خودرو", "driving"), ("پیاده", "walking"), ("دوچرخه", "cycling")]:
            tk.Radiobutton(modes, text=label, value=value, variable=self.travel_mode,
                           bg=COLORS["panel"], fg=COLORS["text"],
                           selectcolor=COLORS["panel2"], activebackground=COLORS["panel"],
                           activeforeground="white", font=("Tahoma", 9)).pack(
                               side="right", padx=(0, 8))

        self._button(self.sidebar, "محاسبه مسیر آزمایشی", self._calculate_route).pack(
            fill="x", padx=18, pady=(13, 5))
        self._button(self.sidebar, "نمایش موقعیت من", self._locate_me, "#245A58").pack(
            fill="x", padx=18, pady=5)

        self._section(self.sidebar, "اطلاعات مسیر")
        info = tk.Label(self.sidebar, textvariable=self.route_info, bg=COLORS["panel2"],
                        fg="#C7D5E8", justify="right", anchor="e",
                        wraplength=285, padx=12, pady=12, font=("Tahoma", 9))
        info.pack(fill="x", padx=18)

        self._section(self.sidebar, "ابزارها")
        tools = tk.Frame(self.sidebar, bg=COLORS["panel"])
        tools.pack(fill="x", padx=18)
        self._button(tools, "تنظیم کلید نشان", self._settings, "#34445D").pack(
            fill="x", pady=3)
        self._button(tools, "باز کردن نقشه نشان در WebView", self._open_neshan_webview,
                     "#34445D").pack(fill="x", pady=3)
        self._button(tools, "درخواست کمک SOS (آزمایشی)", self._sos, "#8C3D4B").pack(
            fill="x", pady=3)
        self._button(tools, "خروجی مختصات CSV", self._export_csv, "#34445D").pack(
            fill="x", pady=3)

        tk.Label(self.sidebar,
                 text="نسخه آزمایشی: مسیر OSRM ترافیک زنده ندارد. SOS در این نسخه پیام واقعی ارسال نمی‌کند.",
                 bg=COLORS["panel"], fg="#8295AF", justify="right",
                 wraplength=295, font=("Tahoma", 8)).pack(fill="x", padx=18, pady=(13, 12))

    def _value_box(self, parent, title, value, accent):
        box = tk.Frame(parent, bg=COLORS["panel2"], highlightbackground=COLORS["line"],
                       highlightthickness=1)
        box.pack(fill="x", padx=18, pady=4)
        tk.Label(box, text="●", fg=accent, bg=COLORS["panel2"],
                 font=("Arial", 12)).pack(side="right", padx=(10, 5), pady=10)
        inner = tk.Frame(box, bg=COLORS["panel2"])
        inner.pack(side="right", fill="x", expand=True, pady=7)
        tk.Label(inner, text=title, bg=COLORS["panel2"], fg=COLORS["muted"],
                 font=("Tahoma", 8), anchor="e").pack(fill="x")
        value_label = tk.Label(inner, text=value, bg=COLORS["panel2"], fg=COLORS["text"],
                               font=("Tahoma", 9), anchor="e")
        value_label.pack(fill="x")
        return value_label

    def _build_map(self, parent):
        toolbar = tk.Frame(parent, bg=COLORS["panel"], height=48)
        toolbar.pack(fill="x")
        toolbar.pack_propagate(False)
        tk.Label(toolbar, text="نقشه تهران  |  برای ثبت مبدأ و مقصد روی نقشه کلیک کنید",
                 bg=COLORS["panel"], fg=COLORS["muted"],
                 font=("Tahoma", 9)).pack(side="right", padx=14, pady=13)

        if tkintermapview is None:
            msg = ("کتابخانه نقشه نصب نیست.\n\n"
                   "برای فعال شدن نقشه اجرا کنید:\n"
                   "py -m pip install tkintermapview")
            tk.Label(parent, text=msg, bg=COLORS["map"], fg="#24364D",
                     font=("Tahoma", 12), justify="center").pack(fill="both", expand=True)
            return

        self.map_widget = tkintermapview.TkinterMapView(
            parent, corner_radius=0, use_database_only=False)
        self.map_widget.pack(fill="both", expand=True)
        self.map_widget.set_position(*TEHRAN)
        self.map_widget.set_zoom(12)
        self.map_widget.add_right_click_menu_command(
            label="ثبت نقطه انتخاب‌شده",
            command=self._map_right_click,
            pass_coords=True)
        self.map_widget.add_left_click_map_command(self._map_left_click)

    def _map_left_click(self, coords):
        self._select_point(coords)

    def _map_right_click(self, coords):
        self._select_point(coords)

    def _select_point(self, coords):
        lat, lon = float(coords[0]), float(coords[1])
        # محدوده تقریبی تهران و حومه برای جلوگیری از ثبت اشتباه
        if not (35.2 <= lat <= 36.1 and 50.7 <= lon <= 52.0):
            if not messagebox.askyesno("تأیید موقعیت", "این نقطه خارج از محدوده تقریبی تهران است. ثبت شود؟"):
                return
        point = (lat, lon)
        if self.origin is None or self.destination is not None:
            self.origin, self.destination = point, None
            self._set_status("مبدأ ثبت شد؛ نقطه بعدی مقصد خواهد بود.")
        else:
            self.destination = point
            self._set_status("مبدأ و مقصد ثبت شدند.")
        self._refresh_markers()
        self._update_point_labels()

    def _refresh_markers(self):
        if not self.map_widget:
            return
        for marker in self.markers:
            try:
                marker.delete()
            except Exception:
                pass
        self.markers.clear()
        if self.route_line:
            try:
                self.route_line.delete()
            except Exception:
                pass
            self.route_line = None
        if self.origin:
            self.markers.append(self.map_widget.set_marker(
                self.origin[0], self.origin[1], text="مبدأ"))
        if self.destination:
            self.markers.append(self.map_widget.set_marker(
                self.destination[0], self.destination[1], text="مقصد"))

    def _update_point_labels(self):
        self.origin_label.config(text=self._fmt(self.origin) if self.origin else "انتخاب نشده")
        self.dest_label.config(text=self._fmt(self.destination) if self.destination else "انتخاب نشده")

    @staticmethod
    def _fmt(point):
        return f"{point[0]:.5f} , {point[1]:.5f}"

    def _clear_points(self):
        self.origin = self.destination = None
        self._refresh_markers()
        self._update_point_labels()
        self.route_info.set("هنوز مسیری محاسبه نشده است.")
        self._set_status("نقاط پاک شدند.")

    def _swap_points(self):
        self.origin, self.destination = self.destination, self.origin
        self._refresh_markers()
        self._update_point_labels()
        self._set_status("مبدأ و مقصد جابه‌جا شدند.")

    def _calculate_route(self):
        if not self.origin or not self.destination:
            messagebox.showinfo("انتخاب نقاط", "ابتدا دو نقطه را روی نقشه انتخاب کنید.")
            return
        if requests is None:
            messagebox.showerror("نیازمندی", "برای محاسبه مسیر، requests را نصب کنید:\npy -m pip install requests")
            return
        self.route_info.set("در حال دریافت مسیر آزمایشی از سرویس OSRM ...")
        self._set_status("در حال محاسبه مسیر...")
        threading.Thread(target=self._route_worker, daemon=True).start()

    def _route_worker(self):
        try:
            lat1, lon1 = self.origin
            lat2, lon2 = self.destination
            # OSRM مختصات را به ترتیب طول جغرافیایی، عرض جغرافیایی می‌گیرد.
            url = (f"https://router.project-osrm.org/route/v1/driving/"
                   f"{lon1},{lat1};{lon2},{lat2}?overview=full&geometries=geojson")
            response = requests.get(url, timeout=20)
            response.raise_for_status()
            data = response.json()
            if data.get("code") != "Ok" or not data.get("routes"):
                raise RuntimeError("مسیری برای این دو نقطه پیدا نشد.")
            route = data["routes"][0]
            coords = route["geometry"]["coordinates"]
            path = [(lat, lon) for lon, lat in coords]
            distance_km = route["distance"] / 1000
            duration_min = route["duration"] / 60
            self.root.after(0, lambda: self._show_route(path, distance_km, duration_min))
        except Exception as exc:
            self.root.after(0, lambda err=str(exc): self._route_error(err))

    def _show_route(self, path, distance_km, duration_min):
        if self.map_widget:
            if self.route_line:
                self.route_line.delete()
            self.route_line = self.map_widget.set_path(path, color="#2878EA", width=5)
            self.map_widget.fit_bounding_box(
                (max(p[0] for p in path), min(p[1] for p in path)),
                (min(p[0] for p in path), max(p[1] for p in path)))
        self.route_info.set(
            f"مسافت تقریبی: {distance_km:.2f} کیلومتر\n"
            f"زمان تخمینی: {duration_min:.0f} دقیقه\n"
            f"شیوه انتخابی: {self.travel_mode.get()}\n"
            "منبع: OSRM آزمایشی؛ بدون ترافیک زنده و تضمین عملیاتی."
        )
        self._set_status("مسیر آزمایشی دریافت شد.")

    def _route_error(self, error):
        self.route_info.set("دریافت مسیر ناموفق بود.")
        self._set_status("خطا در دریافت مسیر.")
        messagebox.showerror("خطای مسیریابی", error)

    def _locate_me(self):
        messagebox.showinfo(
            "موقعیت مکانی",
            "Tkinter به‌تنهایی API استاندارد موقعیت‌یابی مرورگر را ندارد.\n"
            "برای نسخه بعدی می‌توان GPS دستگاه یا موقعیت‌یابی WebView را اضافه کرد."
        )

    def _settings(self):
        win = tk.Toplevel(self.root)
        win.title("تنظیمات سرویس نشان")
        win.configure(bg=COLORS["panel"])
        win.geometry("510x220")
        win.transient(self.root)
        tk.Label(win, text="کلید Web Map نشان", bg=COLORS["panel"],
                 fg=COLORS["text"], font=("Tahoma", 11, "bold")).pack(
                     anchor="e", padx=18, pady=(20, 8))
        entry = tk.Entry(win, textvariable=self.neshan_key, show="•",
                         bg=COLORS["panel2"], fg=COLORS["text"],
                         insertbackground="white", relief="flat",
                         font=("Consolas", 10), justify="left")
        entry.pack(fill="x", padx=18, ipady=9)
        tk.Label(win, text="کلید در فایل محلی تنظیمات ذخیره می‌شود. آن را منتشر نکنید.",
                 bg=COLORS["panel"], fg=COLORS["muted"],
                 font=("Tahoma", 8)).pack(anchor="e", padx=18, pady=8)
        self._button(win, "ذخیره تنظیمات", lambda: (self._save_config(), win.destroy())).pack(
            padx=18, pady=10, anchor="e")

    def _open_neshan_webview(self):
        if webview is None:
            if messagebox.askyesno("WebView نصب نیست",
                    "برای نصب WebView دستور زیر را اجرا کنید:\n"
                    "py -m pip install pywebview\n\n"
                    "آیا صفحه نقشه نشان در مرورگر باز شود؟"):
                import webbrowser
                webbrowser.open("https://neshan.org/maps")
            return
        # پنجره WebView نقشه عمومی نشان را باز می‌کند.
        # اتصال SDK/API اختصاصی نیازمند مستندات جاری و کلید مناسب Web Map است.
        try:
            webview.create_window("نقشه نشان", "https://neshan.org/maps",
                                  width=1100, height=760, resizable=True)
            threading.Thread(target=lambda: webview.start(gui="edgechromium", debug=False),
                             daemon=True).start()
            self._set_status("پنجره WebView نشان باز شد.")
        except Exception as exc:
            messagebox.showerror("WebView", f"باز کردن WebView ناموفق بود:\n{exc}")

    def _sos(self):
        if not messagebox.askyesno("SOS آزمایشی",
                "این نسخه به مخاطب یا مرکز امدادی پیامی ارسال نمی‌کند.\n"
                "فقط یک رویداد آزمایشی ثبت می‌شود. ادامه می‌دهید؟"):
            return
        event = {
            "event": "SOS_TEST",
            "time": datetime.now().isoformat(timespec="seconds"),
            "last_known_location": self.origin or self.destination
        }
        try:
            with open("sos_test_log.jsonl", "a", encoding="utf-8") as f:
                f.write(json.dumps(event, ensure_ascii=False) + "\n")
            messagebox.showinfo("ثبت آزمایشی", "رویداد آزمایشی در sos_test_log.jsonl ثبت شد.")
        except OSError as exc:
            messagebox.showerror("خطا", str(exc))

    def _export_csv(self):
        if not self.origin and not self.destination:
            messagebox.showinfo("خروجی", "هنوز مختصاتی برای خروجی وجود ندارد.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".csv", filetypes=[("CSV", "*.csv")],
            initialfile="tehran_smart_nav_points.csv")
        if not path:
            return
        import csv
        try:
            with open(path, "w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f)
                writer.writerow(["type", "latitude", "longitude"])
                if self.origin:
                    writer.writerow(["origin", self.origin[0], self.origin[1]])
                if self.destination:
                    writer.writerow(["destination", self.destination[0], self.destination[1]])
            self._set_status(f"فایل CSV ذخیره شد: {path}")
        except OSError as exc:
            messagebox.showerror("خطا", str(exc))

    def _set_status(self, message):
        self.status.set(message)

    def _on_close(self):
        self._save_config_quiet()
        self.root.destroy()

    def _save_config_quiet(self):
        try:
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump({"neshan_web_key": self.neshan_key.get().strip()},
                          f, ensure_ascii=False, indent=2)
        except OSError:
            pass


def main():
    root = tk.Tk()
    app = TehranSmartNav(root)
    root.mainloop()


if __name__ == "__main__":
    main()
