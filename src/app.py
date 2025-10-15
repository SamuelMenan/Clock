import tkinter as tk
from src.gui.main_window import MainWindow

def main():
    root = tk.Tk()
    root.title("Reloj")
    root.geometry("480x360")
    app = MainWindow(root)
    app.pack(fill="both", expand=True)
    root.mainloop()

if __name__ == "__main__":
    main()