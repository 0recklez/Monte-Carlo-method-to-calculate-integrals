import tkinter as tk
from tkinter import ttk, messagebox
import random
import math


class MonteCarloApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Вычисление интеграла методом Монте-Карло")
        self.root.geometry("1100x680")
        self.root.resizable(False, False)
        self.root.configure(bg="#1e1e2e")

        self.create_widgets()

    def create_widgets(self):
        # ── Заголовок ──────────────────────────────────────────────────────────
        title = tk.Label(
            self.root,
            text="Вычисление интеграла методом Монте-Карло",
            font=("Courier New", 15, "bold"),
            bg="#1e1e2e", fg="#cdd6f4"
        )
        title.pack(pady=(12, 6))

        # ── Основной контейнер: левая панель + правая (canvas + результаты) ──
        main_frame = tk.Frame(self.root, bg="#1e1e2e")
        main_frame.pack(fill="both", expand=True, padx=12, pady=4)

        # ── ЛЕВАЯ ПАНЕЛЬ ───────────────────────────────────────────────────────
        left = tk.Frame(main_frame, bg="#1e1e2e", width=310)
        left.pack(side="left", fill="y", padx=(0, 10))
        left.pack_propagate(False)

        # Входные данные
        input_frame = tk.LabelFrame(
            left, text=" Входные данные ", padx=10, pady=10,
            bg="#313244", fg="#89b4fa",
            font=("Courier New", 10, "bold"),
            bd=2, relief="groove"
        )
        input_frame.pack(fill="x", pady=(0, 8))

        lbl_style = dict(bg="#313244", fg="#cdd6f4", font=("Courier New", 10))
        entry_style = dict(
            width=18, bg="#45475a", fg="#cdd6f4", insertbackground="#cdd6f4",
            relief="flat", font=("Courier New", 10), bd=4
        )

        tk.Label(input_frame, text="Нижний предел a:", **lbl_style).grid(
            row=0, column=0, sticky="w", pady=5)
        self.entry_a = tk.Entry(input_frame, **entry_style)
        self.entry_a.grid(row=0, column=1, pady=5, padx=5)

        tk.Label(input_frame, text="Верхний предел b:", **lbl_style).grid(
            row=1, column=0, sticky="w", pady=5)
        self.entry_b = tk.Entry(input_frame, **entry_style)
        self.entry_b.grid(row=1, column=1, pady=5, padx=5)

        tk.Label(input_frame, text="Число испытаний N:", **lbl_style).grid(
            row=2, column=0, sticky="w", pady=5)
        self.entry_n = tk.Entry(input_frame, **entry_style)
        self.entry_n.grid(row=2, column=1, pady=5, padx=5)

        tk.Label(input_frame, text="Функция:", **lbl_style).grid(
            row=3, column=0, sticky="w", pady=5)

        self.function_var = tk.StringVar()
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Dark.TCombobox",
            fieldbackground="#45475a", background="#45475a",
            foreground="#cdd6f4", selectbackground="#585b70",
            selectforeground="#cdd6f4"
        )
        self.function_box = ttk.Combobox(
            input_frame, textvariable=self.function_var,
            state="readonly", width=20, style="Dark.TCombobox",
            font=("Courier New", 10)
        )
        self.function_box["values"] = [
            "f(x) = x²",
            "f(x) = sin(x)",
            "f(x) = eˣ",
            "f(x) = 1/(1+x²)"
        ]
        self.function_box.current(0)
        self.function_box.grid(row=3, column=1, pady=5, padx=5, sticky="w")

        # Кнопки
        btn_frame = tk.Frame(left, bg="#1e1e2e")
        btn_frame.pack(fill="x", pady=6)

        tk.Button(
            btn_frame, text="▶  Вычислить",
            font=("Courier New", 11, "bold"),
            bg="#89b4fa", fg="#1e1e2e",
            activebackground="#74c7ec", activeforeground="#1e1e2e",
            relief="flat", bd=0, padx=8, pady=6,
            cursor="hand2",
            command=self.calculate_integral
        ).pack(side="left", expand=True, fill="x", padx=(0, 5))

        tk.Button(
            btn_frame, text="✕  Очистить",
            font=("Courier New", 11),
            bg="#45475a", fg="#cdd6f4",
            activebackground="#585b70", activeforeground="#cdd6f4",
            relief="flat", bd=0, padx=8, pady=6,
            cursor="hand2",
            command=self.clear_fields
        ).pack(side="left", expand=True, fill="x")

        # Результаты
        res_frame = tk.LabelFrame(
            left, text=" Результаты ", padx=8, pady=8,
            bg="#313244", fg="#89b4fa",
            font=("Courier New", 10, "bold"),
            bd=2, relief="groove"
        )
        res_frame.pack(fill="both", expand=True)

        self.result_text = tk.Text(
            res_frame, wrap="word",
            font=("Courier New", 9),
            bg="#1e1e2e", fg="#cdd6f4",
            insertbackground="#cdd6f4",
            relief="flat", bd=0,
            selectbackground="#585b70"
        )
        scrollbar = tk.Scrollbar(res_frame, command=self.result_text.yview,
                                  bg="#45475a", troughcolor="#313244")
        self.result_text.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.result_text.pack(fill="both", expand=True)

        # Цветовые теги для результатов
        self.result_text.tag_config("header", foreground="#89b4fa", font=("Courier New", 9, "bold"))
        self.result_text.tag_config("value",  foreground="#a6e3a1")
        self.result_text.tag_config("error",  foreground="#f38ba8")
        self.result_text.tag_config("sep",    foreground="#45475a")

        # ПРАВАЯ ПАНЕЛЬ: Canvas
        right = tk.Frame(main_frame, bg="#1e1e2e")
        right.pack(side="left", fill="both", expand=True)

        canvas_lf = tk.LabelFrame(
            right, text=" Визуализация ", padx=6, pady=6,
            bg="#313244", fg="#89b4fa",
            font=("Courier New", 10, "bold"),
            bd=2, relief="groove"
        )
        canvas_lf.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(
            canvas_lf, bg="#1e1e2e",
            highlightthickness=0
        )
        self.canvas.pack(fill="both", expand=True)

        legend_frame = tk.Frame(right, bg="#1e1e2e")
        legend_frame.pack(fill="x", pady=(4, 2))

        legends = [
            ("#89b4fa", "Функция f(x)"),
            ("#a6e3a1", "Площадь интеграла"),
            ("#a6e3a1", "Точки попавшие"),
            ("#f38ba8", "Точки не попавшие"),
        ]
        for color, label in legends:
            dot = tk.Canvas(legend_frame, width=12, height=12,
                            bg="#1e1e2e", highlightthickness=0)
            dot.create_oval(1, 1, 11, 11, fill=color, outline="")
            dot.pack(side="left", padx=(8, 2))
            tk.Label(legend_frame, text=label,
                     font=("Courier New", 8), bg="#1e1e2e", fg="#a6adc8").pack(side="left", padx=(0, 10))

        # Нарисовать пустые оси при старте
        self.root.update_idletasks()
        self.draw_empty_axes()


    def get_function(self, name):
        funcs = {
            "f(x) = x²":        lambda x: x ** 2,
            "f(x) = sin(x)":    lambda x: math.sin(x),
            "f(x) = eˣ":        lambda x: math.exp(x),
            "f(x) = 1/(1+x²)":  lambda x: 1 / (1 + x ** 2),
        }
        return funcs.get(name)

    def exact_integral(self, name, a, b):
        if name == "f(x) = x²":
            return (b ** 3 - a ** 3) / 3
        elif name == "f(x) = sin(x)":
            return -math.cos(b) + math.cos(a)
        elif name == "f(x) = eˣ":
            return math.exp(b) - math.exp(a)
        elif name == "f(x) = 1/(1+x²)":
            return math.atan(b) - math.atan(a)
        return None

    # ── Метод Монте-Карло

    def monte_carlo_integral(self, f, a, b, n):
        """Возвращает приближение, первые 10 точек и все точки для визуализации."""
        total = 0
        points_data = []   # первые 10 для текста
        all_points = []    # все точки для canvas

        # Найдём диапазон f для прямоугольника
        xs_sample = [a + (b - a) * i / 200 for i in range(201)]
        ys_sample = [f(x) for x in xs_sample]
        f_min = min(0, min(ys_sample))
        f_max = max(ys_sample)

        height = f_max - f_min if f_max != f_min else 1.0

        for i in range(n):
            x = random.uniform(a, b)
            y = random.uniform(f_min, f_max)
            fx = f(x)
            total += fx

            inside = (f_min >= 0 and 0 <= y <= fx) or \
                     (f_min < 0 and fx >= 0 and f_min <= y <= fx) or \
                     (f_min < 0 and fx < 0 and fx <= y <= 0)

            all_points.append((x, y, inside))
            if i < 10:
                points_data.append((i + 1, x, fx))

        average = total / n
        integral = (b - a) * average
        return integral, points_data, all_points, f_min, f_max

    # Рисование

    def draw_empty_axes(self):
        self.canvas.delete("all")
        W = self.canvas.winfo_width()
        H = self.canvas.winfo_height()
        if W < 10 or H < 10:
            return

        pad = 50
        # Оси
        self.canvas.create_line(pad, H - pad, W - pad, H - pad,
                                fill="#585b70", width=1)  # X
        self.canvas.create_line(pad, pad, pad, H - pad,
                                fill="#585b70", width=1)  # Y

        self.canvas.create_text(W // 2, H - 14,
                                text="Загрузите данные и нажмите «Вычислить»",
                                fill="#585b70", font=("Courier New", 10))

    def draw_visualization(self, f, a, b, all_points, f_min, f_max):
        self.canvas.delete("all")
        W = self.canvas.winfo_width()
        H = self.canvas.winfo_height()
        if W < 10 or H < 10:
            return

        pad_l, pad_r, pad_t, pad_b = 58, 20, 20, 44
        plot_w = W - pad_l - pad_r
        plot_h = H - pad_t - pad_b

        # Диапазон с небольшим отступом
        x_range = b - a if b != a else 1
        y_range = f_max - f_min if f_max != f_min else 1
        x_margin = x_range * 0.05
        y_margin = y_range * 0.08

        x_min_v = a - x_margin
        x_max_v = b + x_margin
        y_min_v = f_min - y_margin
        y_max_v = f_max + y_margin

        def to_canvas(x, y):
            cx = pad_l + (x - x_min_v) / (x_max_v - x_min_v) * plot_w
            cy = pad_t + (1 - (y - y_min_v) / (y_max_v - y_min_v)) * plot_h
            return cx, cy

        grid_color = "#313244"
        for i in range(5):
            gy = y_min_v + (y_max_v - y_min_v) * i / 4
            cx1, cy1 = to_canvas(x_min_v, gy)
            cx2, cy2 = to_canvas(x_max_v, gy)
            self.canvas.create_line(cx1, cy1, cx2, cy2, fill=grid_color, dash=(3, 4))
            label = f"{gy:.2f}"
            self.canvas.create_text(pad_l - 5, cy1, text=label,
                                    fill="#6c7086", font=("Courier New", 7), anchor="e")

        for i in range(5):
            gx = x_min_v + (x_max_v - x_min_v) * i / 4
            cx1, cy1 = to_canvas(gx, y_min_v)
            cx2, cy2 = to_canvas(gx, y_max_v)
            self.canvas.create_line(cx1, cy1, cx2, cy2, fill=grid_color, dash=(3, 4))
            label = f"{gx:.2f}"
            self.canvas.create_text(cx1, H - pad_b + 12, text=label,
                                    fill="#6c7086", font=("Courier New", 7))

        if y_min_v <= 0 <= y_max_v:
            cx1, cy0 = to_canvas(x_min_v, 0)
            cx2, _   = to_canvas(x_max_v, 0)
            self.canvas.create_line(cx1, cy0, cx2, cy0, fill="#585b70", width=1)

        steps = 300
        xs = [a + (b - a) * i / steps for i in range(steps + 1)]
        ys = [f(x) for x in xs]

        # Полигон: идём по кривой, потом обратно по нулевой линии
        poly_pts = []
        for x, y in zip(xs, ys):
            cx, cy = to_canvas(x, y)
            poly_pts.extend([cx, cy])
        # Закрываем до оси x (y=0 или f_min)
        base_y = max(0, f_min)
        for x, y in zip(reversed(xs), [base_y] * len(xs)):
            cx, cy = to_canvas(x, y)
            poly_pts.extend([cx, cy])

        if len(poly_pts) >= 4:
            self.canvas.create_polygon(poly_pts,
                                       fill="#1e4a2a", outline="",
                                       stipple="gray50")

        # Случайные точки (ограничены до 2000 для скорости)
        max_draw = min(len(all_points), 2000)
        step = max(1, len(all_points) // max_draw)
        r = 2  # радиус точки

        for pt in all_points[::step]:
            px, py, inside = pt
            cx, cy = to_canvas(px, py)
            color = "#a6e3a1" if inside else "#f38ba8"
            self.canvas.create_oval(cx - r, cy - r, cx + r, cy + r,
                                    fill=color, outline="", tags="point")

        curve_pts = []
        for x, y in zip(xs, ys):
            cx, cy = to_canvas(x, y)
            curve_pts.extend([cx, cy])
        if len(curve_pts) >= 4:
            self.canvas.create_line(curve_pts, fill="#89b4fa", width=2, smooth=True)

        for val, label in [(a, "a"), (b, "b")]:
            cx, cy_top = to_canvas(val, y_max_v)
            _, cy_bot  = to_canvas(val, y_min_v)
            self.canvas.create_line(cx, cy_top, cx, cy_bot,
                                    fill="#f9e2af", width=1, dash=(5, 3))
            self.canvas.create_text(cx, H - pad_b + 25,
                                    text=label, fill="#f9e2af",
                                    font=("Courier New", 9, "bold"))

        ax_color = "#6c7086"
        self.canvas.create_line(pad_l, H - pad_b, W - pad_r, H - pad_b,
                                fill=ax_color, width=1)
        self.canvas.create_line(pad_l, pad_t, pad_l, H - pad_b,
                                fill=ax_color, width=1)

        self.canvas.create_text(W - pad_r, H - pad_b + 20,
                                text="x", fill="#cdd6f4",
                                font=("Courier New", 10, "italic"))
        self.canvas.create_text(pad_l - 40, pad_t + 6,
                                text="f(x)", fill="#cdd6f4",
                                font=("Courier New", 9, "italic"))


    def calculate_integral(self):
        self.result_text.delete(1.0, tk.END)

        a_text = self.entry_a.get().strip()
        if not a_text:
            messagebox.showerror("Ошибка", "Введите значение нижнего предела a.")
            return
        try:
            a = float(a_text)
        except ValueError:
            messagebox.showerror("Ошибка", "Нижний предел a должен быть числом.")
            return

        b_text = self.entry_b.get().strip()
        if not b_text:
            messagebox.showerror("Ошибка", "Введите значение верхнего предела b.")
            return
        try:
            b = float(b_text)
        except ValueError:
            messagebox.showerror("Ошибка", "Верхний предел b должен быть числом.")
            return

        n_text = self.entry_n.get().strip()
        if not n_text:
            messagebox.showerror("Ошибка", "Введите число испытаний N.")
            return
        if not n_text.isdigit():
            messagebox.showerror("Ошибка",
                                 "Число испытаний N должно быть целым положительным числом.")
            return
        n = int(n_text)
        if n <= 0:
            messagebox.showerror("Ошибка", "Число испытаний N должно быть больше нуля.")
            return
        if a >= b:
            messagebox.showerror("Ошибка",
                                 "Нижний предел a должен быть меньше верхнего предела b.")
            return

        func_name = self.function_var.get()
        f = self.get_function(func_name)

        try:
            approx_value, points_data, all_points, f_min, f_max = \
                self.monte_carlo_integral(f, a, b, n)
            exact_value = self.exact_integral(func_name, a, b)
            abs_error = abs(exact_value - approx_value)
            rel_error = abs_error / abs(exact_value) * 100 if exact_value != 0 else 0

            def ins(text, tag=None):
                if tag:
                    self.result_text.insert(tk.END, text, tag)
                else:
                    self.result_text.insert(tk.END, text)

            ins("ФУНКЦИЯ\n", "header")
            ins(f"  {func_name}\n\n")

            ins("ПАРАМЕТРЫ\n", "header")
            ins(f"  a = {a},  b = {b},  N = {n}\n\n")

            ins("ПЕРВЫЕ 10 ТОЧЕК\n", "header")
            ins("  №    x              f(x)\n", "sep")
            ins("  " + "─" * 30 + "\n", "sep")
            for num, x, fx in points_data:
                ins(f"  {num:<3}  {x:<13.6f}  {fx:.6f}\n")

            ins("\nРЕЗУЛЬТАТЫ\n", "header")
            ins(f"  Приближение:  ", )
            ins(f"{approx_value:.10f}\n", "value")
            ins(f"  Точное:       ")
            ins(f"{exact_value:.10f}\n", "value")
            ins(f"  Абс. погр.:   ")
            ins(f"{abs_error:.10f}\n", "error")
            ins(f"  Отн. погр.:   ")
            ins(f"{rel_error:.6f}%\n", "error")

            self.root.update_idletasks()
            self.draw_visualization(f, a, b, all_points, f_min, f_max)

        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка при вычислении:\n{e}")

    def clear_fields(self):
        self.entry_a.delete(0, tk.END)
        self.entry_b.delete(0, tk.END)
        self.entry_n.delete(0, tk.END)
        self.function_box.current(0)
        self.result_text.delete(1.0, tk.END)
        self.draw_empty_axes()


if __name__ == "__main__":
    root = tk.Tk()
    app = MonteCarloApp(root)
    root.mainloop()