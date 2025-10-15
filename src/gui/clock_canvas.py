import tkinter as tk
import math
from datetime import datetime

class ClockCanvas(tk.Canvas):
    def __init__(self, master, size=300, update_ms=100, *args, **kwargs):
        super().__init__(master, width=size, height=size, bg="white", highlightthickness=0, *args, **kwargs)
        self.size = size
        self.update_ms = update_ms
        self.center = (size / 2, size / 2)
        self.radius = min(self.center) - 10
        self.hour_hand = None
        self.minute_hand = None
        self.second_hand = None
        self.center_dot = None
        self.ticks = []
        self.numbers = []
        self.digital_label = None
        self.show_seconds = True
        self.bind("<Configure>", self._on_resize)
        self._draw_face()
        self._update_loop()

    def _on_resize(self, event):
        # Mantener el canvas cuadrado y redibujar la cara
        size = min(event.width, event.height)
        self.size = size
        self.config(width=size, height=size)
        self.center = (size / 2, size / 2)
        self.radius = min(self.center) - 10
        self.delete("all")
        self._draw_face()

    def _draw_face(self):
        cx, cy = self.center
        r = self.radius
        # borde
        self.create_oval(cx - r, cy - r, cx + r, cy + r, outline="#333", width=3, fill="#fff")
        # marcas de minutos/hora
        for i in range(60):
            angle = math.radians(i * 6)
            inner = 0.9 if i % 5 == 0 else 0.95
            x1 = cx + r * inner * math.sin(angle)
            y1 = cy - r * inner * math.cos(angle)
            x2 = cx + r * math.sin(angle)
            y2 = cy - r * math.cos(angle)
            width = 3 if i % 5 == 0 else 1
            color = "#000"
            self.ticks.append(self.create_line(x1, y1, x2, y2, fill=color, width=width))
        # números 1-12
        for h in range(1, 13):
            ang = math.radians(h * 30)
            nx = cx + (r * 0.75) * math.sin(ang)
            ny = cy - (r * 0.75) * math.cos(ang)
            self.numbers.append(self.create_text(nx, ny, text=str(h), font=("Helvetica", max(8, int(r*0.08))), fill="#111"))

        # crear manos iniciales (líneas)
        self.hour_hand = self.create_line(cx, cy, cx, cy - r * 0.5, width=6, fill="#222", capstyle="round")
        self.minute_hand = self.create_line(cx, cy, cx, cy - r * 0.75, width=4, fill="#333", capstyle="round")
        self.second_hand = self.create_line(cx, cy, cx, cy - r * 0.85, width=2, fill="red", capstyle="round")
        self.center_dot = self.create_oval(cx - 6, cy - 6, cx + 6, cy + 6, fill="#000")

    def set_digital_label(self, label_widget):
        self.digital_label = label_widget

    def _angle_coords(self, angle_deg, length):
        # Calcula coordenadas finales desde el centro dado ángulo en grados y longitud (proporción del radio)
        ang_rad = math.radians(angle_deg)
        cx, cy = self.center
        x = cx + length * math.sin(ang_rad)
        y = cy - length * math.cos(ang_rad)
        return x, y

    def _update_loop(self):
        now = datetime.now()
        h = now.hour % 12
        m = now.minute
        s = now.second + now.microsecond / 1_000_000

        # Calcular ángulos
        ang_hour = (h + m / 60 + s / 3600) * 30          # 360/12 = 30
        ang_min = (m + s / 60) * 6                       # 360/60 = 6
        ang_sec = s * 6

        cx, cy = self.center
        r = self.radius

        # Coordenadas finales
        hx, hy = self._angle_coords(ang_hour, r * 0.5)
        mx, my = self._angle_coords(ang_min, r * 0.75)
        sx, sy = self._angle_coords(ang_sec, r * 0.85)

        # Actualizar líneas (coords: x1,y1,x2,y2)
        self.coords(self.hour_hand, cx, cy, hx, hy)
        self.coords(self.minute_hand, cx, cy, mx, my)
        self.coords(self.second_hand, cx, cy, sx, sy)

        # Actualizar etiqueta digital si existe
        if self.digital_label is not None:
            fmt = now.strftime("%H:%M:%S") if self.show_seconds else now.strftime("%H:%M")
            self.digital_label.config(text=fmt)

        # programar siguiente actualización
        self.after(self.update_ms, self._update_loop)

    def toggle_seconds(self):
        self.show_seconds = not self.show_seconds
        return self.show_seconds