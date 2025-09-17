import csv, math, os, tkinter as tk
from tkinter import filedialog, messagebox, ttk

# function
def _sum_values(d): return sum(d.values())

# class
class Exhibit:
    def __init__(self, name: str, category: str, firm: str, price: float, year: int):
        self.name = str(name); self.category = str(category); self.firm = str(firm)
        self.price = float(price); self.year = int(year)
    # method
    def as_row(self): return [self.name, self.category, self.firm, f"{self.price}", f"{self.year}"]

# class
class ExhibitHall:
    def __init__(self):
        self.items: list[Exhibit] = []
        self.palette = ["#4C78A8","#F58518","#E45756","#72B7B2","#54A24B","#EECA3B","#B279A2","#FF9DA7","#9D755D","#BAB0AC","#5F9ED1","#F28E2B"]
    # method
    def load_csv(self, path: str):
        items = []
        with open(path, "r", encoding="utf-8-sig", newline="") as f:
            rdr = csv.reader(f); header = next(rdr, None)
            if header is None: raise ValueError("Пустой файл.")
            def is_header(h): return len(h)>=3 and (h[0].lower() in ("name","название"))
            rows = list(rdr) if is_header(header) else [header]+list(rdr)
            ln = 1
            for row in rows:
                ln += 1
                if len(row) < 3: raise ValueError(f"Строка {ln}: минимум name,category,firm.")
                name=row[0]; category=row[1]; firm=row[2]
                price=float(row[3]) if len(row)>=4 and row[3] != "" else 0.0
                year=int(float(row[4])) if len(row)>=5 and row[4] != "" else 0
                items.append(Exhibit(name,category,firm,price,year))
        self.items = items
    # method
    def save_csv(self, path: str):
        with open(path, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f); w.writerow(["name","category","firm","price","year"])
            for it in self.items: w.writerow(it.as_row())
    # method
    def segment_by_category(self) -> dict:
        d = {}
        for it in self.items: d[it.category] = d.get(it.category, 0) + 1
        return d
    # method
    def segment_by_firm(self) -> dict:
        d = {}
        for it in self.items: d[it.firm] = d.get(it.firm, 0) + 1
        return d

# class
class ExhibitApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Л.р. №8 — Вариант 21: Экспонаты (ООП + Tkinter)")
        self.geometry("980x640"); self.minsize(900,560)
        self.configure(bg="#F5F7FB"); self.option_add("*Font", ("Segoe UI", 10))
        st = ttk.Style(self); st.theme_use("clam")
        st.configure("TFrame", background="#F5F7FB"); st.configure("TLabel", background="#F5F7FB", foreground="#1F2937")
        st.configure("TButton", padding=6, relief="flat", background="#E8EEF8", foreground="#1F2937"); st.map("TButton", background=[("active","#D9E5FF")])
        st.configure("TRadiobutton", background="#F5F7FB"); st.configure("TEntry", fieldbackground="#FFFFFF", foreground="#1F2937")

        top = ttk.Frame(self, padding=(10,10)); top.pack(side="top", fill="x")
        self.mode = tk.StringVar(value="category")
        ttk.Button(top, text="Открыть CSV", command=self.on_open).pack(side="left")
        ttk.Button(top, text="Сохранить CSV", command=self.on_save).pack(side="left", padx=(8,12))
        ttk.Radiobutton(top, text="Категории", variable=self.mode, value="category", command=self.on_build).pack(side="left")
        ttk.Radiobutton(top, text="Фирмы", variable=self.mode, value="firm", command=self.on_build).pack(side="left", padx=(6,12))
        ttk.Button(top, text="Построить", command=self.on_build).pack(side="left")
        self.title_lbl = ttk.Label(top, text="Готово к работе"); self.title_lbl.pack(side="right")

        center = ttk.Frame(self, padding=(6,4)); center.pack(side="top", fill="both", expand=True)
        self.canvas = tk.Canvas(center, bg="#FFFFFF", highlightthickness=1, highlightbackground="#E5E7EB"); self.canvas.pack(fill="both", expand=True)

        bottom = ttk.Frame(self, padding=(10,6)); bottom.pack(side="bottom", fill="x")
        self.status = ttk.Label(bottom, text="Нет данных."); self.status.pack(side="left")

        self.hall = ExhibitHall(); self.stats = {}
        self.bind("<Configure>", lambda e: self.redraw())

    # method
    def on_open(self):
        path = filedialog.askopenfilename(title="Выберите CSV", filetypes=[("CSV файлы","*.csv"),("Все файлы","*.*")])
        if not path:
            return
        try:
            self.hall.load_csv(path)
            self.status.configure(text=f"Загружено: {len(self.hall.items)} экспонатов")
            self.title_lbl.configure(text=os.path.basename(path))
            self.stats = {}
            self.redraw()
        except Exception as e:
            messagebox.showerror("Ошибка загрузки", str(e))

    # method
    def on_save(self):
        if not self.hall.items:
            messagebox.showwarning("Пусто","Нет данных для сохранения.")
            return
        path = filedialog.asksaveasfilename(title="Сохранить как CSV", defaultextension=".csv", filetypes=[("CSV файлы","*.csv")])
        if not path:
            return
        try:
            self.hall.save_csv(path)
            self.status.configure(text=f"Сохранено в: {os.path.basename(path)}")
        except Exception as e:
            messagebox.showerror("Ошибка сохранения", str(e))

    # method
    def on_build(self):
        if not self.hall.items:
            messagebox.showwarning("Пусто","Сначала откройте CSV.")
            return
        self.stats = self.hall.segment_by_category() if self.mode.get()=="category" else self.hall.segment_by_firm()
        tag = "Категории" if self.mode.get()=="category" else "Фирмы"
        self.status.configure(text=f"Сегментация: {tag} — {len(self.stats)} групп")
        self.redraw()

    # method
    def redraw(self):
        self.canvas.delete("all")
        w = max(10, self.canvas.winfo_width()); h = max(10, self.canvas.winfo_height())
        cx, cy = int(w*0.42), int(h*0.52); r = int(min(w*0.36, h*0.42))
        self.canvas.create_text(18, 18, text=("Круговая по категориям" if self.mode.get()=="category" else "Круговая по фирмам"), anchor="w", fill="#111827", font=("Segoe UI", 12, "bold"))
        if not self.stats:
            self.canvas.create_text(w//2, h//2, text="Нажмите «Построить»", fill="#9CA3AF", font=("Segoe UI", 12))
            return
        total = _sum_values(self.stats); start = 0.0; idx = 0
        bbox = (cx-r, cy-r, cx+r, cy+r)
        for key, val in sorted(self.stats.items(), key=lambda kv: (-kv[1], kv[0])):
            frac = val/total; extent = max(0.8, 360.0*frac)
            color = self.hall.palette[idx % len(self.hall.palette)]; idx += 1
            self.canvas.create_arc(*bbox, start=-start, extent=-extent, fill=color, outline="#FFFFFF", width=2, style="pieslice")
            start += extent
        inner = max(6, min(r-4, int(r*0.52)))
        self.canvas.create_oval(cx-inner, cy-inner, cx+inner, cy+inner, fill="#FFFFFF", outline="#FFFFFF")
        self.canvas.create_text(cx, cy, text=str(total), fill="#111827", font=("Segoe UI", 18, "bold"))

        legend_x = int(w*0.72); legend_y = int(h*0.18); bx = legend_x; by = legend_y; box = 14; pad = 8; idx = 0
        self.canvas.create_text(legend_x, legend_y-24, text="Легенда", fill="#111827", font=("Segoe UI", 11, "bold"))
        for key, val in sorted(self.stats.items(), key=lambda kv: (-kv[1], kv[0])):
            color = self.hall.palette[idx % len(self.hall.palette)]; idx += 1
            pct = int(val/total*100)
            self.canvas.create_rectangle(bx, by, bx+box, by+box, fill=color, outline="")
            self.canvas.create_text(bx+box+8, by+box/2, text=f"{key}: {val} ({pct}%)", anchor="w", fill="#1F2937")
            by += box + pad

if __name__ == "__main__":
    app = ExhibitApp(); app.mainloop()
