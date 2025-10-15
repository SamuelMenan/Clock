import tkinter as tk
from .clock_canvas import ClockCanvas
import tkinter.messagebox as messagebox
import datetime

# intentar usar winsound en Windows para sonido; si no está disponible, solo omitir sonido
try:
    import winsound
    _HAS_SOUND = True
except Exception:
    _HAS_SOUND = False

class MainWindow(tk.Frame):
    def __init__(self, master, *args, **kwargs):
        super().__init__(master, *args, **kwargs)
        # Layout: canvas a la izquierda, controles a la derecha
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=0)
        self.rowconfigure(0, weight=1)

        self.clock = ClockCanvas(self, size=320, update_ms=100)
        self.clock.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

        panel = tk.Frame(self)
        panel.grid(row=0, column=1, sticky="ns", padx=8, pady=8)

        # etiqueta digital
        self.digital = tk.Label(panel, text="", font=("Helvetica", 14))
        self.digital.pack(pady=(0, 10))
        self.clock.set_digital_label(self.digital)

        # botones de control
        self.btn_toggle_seconds = tk.Button(panel, text="Alternar segundos", command=self._toggle_seconds)
        self.btn_toggle_seconds.pack(fill="x", pady=4)

        self.btn_toggle_digital = tk.Button(panel, text="Mostrar/Ocultar digital", command=self._toggle_digital)
        self.btn_toggle_digital.pack(fill="x", pady=4)

        self.btn_quit = tk.Button(panel, text="Salir", command=self.master.quit)
        self.btn_quit.pack(fill="x", pady=(20, 0))

        # ---- NUEVO: UI de alarmas ----
        tk.Label(panel, text="Alarma (HH:MM o HH:MM:SS):").pack(pady=(12, 2))
        entry_frame = tk.Frame(panel)
        entry_frame.pack(fill="x")
        self.alarm_entry = tk.Entry(entry_frame)
        self.alarm_entry.pack(side="left", fill="x", expand=True, padx=(0,4))
        self.btn_add_alarm = tk.Button(entry_frame, text="Agregar", command=self._add_alarm)
        self.btn_add_alarm.pack(side="right")

        tk.Label(panel, text="Alarmas:").pack(anchor="w", pady=(8, 2))
        self.alarm_listbox = tk.Listbox(panel, height=6)
        self.alarm_listbox.pack(fill="both", pady=(0, 6))

        btns_frame = tk.Frame(panel)
        btns_frame.pack(fill="x")
        self.btn_toggle_alarm = tk.Button(btns_frame, text="Activar/Desactivar", command=self._toggle_selected_alarm)
        self.btn_toggle_alarm.pack(side="left", fill="x", expand=True, padx=(0,4))
        self.btn_remove_alarm = tk.Button(btns_frame, text="Eliminar", command=self._remove_selected_alarm)
        self.btn_remove_alarm.pack(side="right", fill="x", expand=True)

        # lista de alarmas: cada elemento dict{'time':"HH:MM[:SS]", 'enabled':bool}
        self.alarms = []
        # para evitar re-disparo inmediato
        self._last_triggered = set()

        # iniciar loop de comprobación de alarmas
        self.after(500, self._alarms_check_loop)

    def _toggle_seconds(self):
        show = self.clock.toggle_seconds()
        self.btn_toggle_seconds.config(text="Ocultar segundos" if show else "Mostrar segundos")

    def _toggle_digital(self):
        if self.digital.winfo_viewable():
            self.digital.pack_forget()
        else:
            self.digital.pack(pady=(0, 10))

    def run(self):
        self.master.mainloop()

    # ----------------- métodos de alarma -----------------
    def _add_alarm(self):
        txt = self.alarm_entry.get().strip()
        if not txt:
            return
        # validar formato HH:MM[:SS]
        parsed = None
        for fmt in ("%H:%M:%S", "%H:%M"):
            try:
                parsed = datetime.datetime.strptime(txt, fmt)
                # normalizar a cadena con el mismo formato ingresado
                break
            except Exception:
                parsed = None
        if parsed is None:
            messagebox.showerror("Formato inválido", "Use HH:MM o HH:MM:SS (24h).")
            return
        # guardar exactamente como ingresado (pero normalizar padding)
        def norm(s):
            parts = s.split(":")
            parts = [p.zfill(2) for p in parts]
            return ":".join(parts)
        time_str = norm(txt)
        alarm = {"time": time_str, "enabled": True}
        self.alarms.append(alarm)
        self._refresh_alarm_listbox()
        self.alarm_entry.delete(0, "end")

    def _refresh_alarm_listbox(self):
        self.alarm_listbox.delete(0, "end")
        for a in self.alarms:
            mark = "[ON] " if a["enabled"] else "[OFF]"
            self.alarm_listbox.insert("end", f'{mark}{a["time"]}')

    def _remove_selected_alarm(self):
        sel = self.alarm_listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        del self.alarms[idx]
        self._refresh_alarm_listbox()

    def _toggle_selected_alarm(self):
        sel = self.alarm_listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        self.alarms[idx]["enabled"] = not self.alarms[idx]["enabled"]
        self._refresh_alarm_listbox()

    def _alarms_check_loop(self):
        now = datetime.datetime.now()
        now_hms = now.strftime("%H:%M:%S")
        now_hm = now.strftime("%H:%M")
        for idx, a in enumerate(list(self.alarms)):
            if not a["enabled"]:
                continue
            alarm_t = a["time"]
            # comprobar con o sin segundos según formato
            match = False
            if len(alarm_t.split(":")) == 3:
                if alarm_t == now_hms:
                    match = True
            else:
                if alarm_t == now_hm:
                    match = True
            if match:
                # evitar re-disparo múltiple: clave por alarm_time + fecha
                key = f"{alarm_t}|{now.date().isoformat()}"
                if key in self._last_triggered:
                    continue
                self._last_triggered.add(key)
                # al disparar, desactivar para evitar loops continuos (se puede reactiva manualmente)
                a["enabled"] = False
                self._refresh_alarm_listbox()
                self._trigger_alarm(alarm_t)
        # programar próxima comprobación (cada 700ms)
        self.after(700, self._alarms_check_loop)

    def _trigger_alarm(self, alarm_time):
        # reproducir sonido (si disponible) y mostrar modal
        if _HAS_SOUND:
            try:
                # reproducir sonido del sistema de forma asíncrona
                winsound.PlaySound("SystemExclamation", winsound.SND_ALIAS | winsound.SND_ASYNC)
            except Exception:
                pass

        # modal no bloqueante relativo a la ventana principal
        top = tk.Toplevel(self)
        top.title("¡Alarma!")
        top.geometry("300x140")
        top.transient(self.master)
        tk.Label(top, text=f"Alarma: {alarm_time}", font=("Helvetica", 14, "bold")).pack(pady=(12,8))
        tk.Label(top, text="La alarma se ha activado.", font=("Helvetica", 11)).pack(pady=(0,8))

        def _stop_and_close():
            if _HAS_SOUND:
                try:
                    # detener sonido
                    winsound.PlaySound(None, winsound.SND_PURGE)
                except Exception:
                    try:
                        winsound.PlaySound(None, winsound.SND_ASYNC)
                    except Exception:
                        pass
            top.destroy()

        tk.Button(top, text="Detener", command=_stop_and_close).pack(pady=(6,0))
        # asegurar foco
        top.grab_set()
        top.lift()