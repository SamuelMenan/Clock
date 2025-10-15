from tkinter import Button, Label, Frame

class CustomButton(Button):
    def __init__(self, master=None, **kwargs):
        super().__init__(master, **kwargs)
        self.config(padx=10, pady=5, bg='lightblue', fg='black', font=('Arial', 12))

class CustomLabel(Label):
    def __init__(self, master=None, **kwargs):
        super().__init__(master, **kwargs)
        self.config(bg='white', fg='black', font=('Arial', 12))

class CustomFrame(Frame):
    def __init__(self, master=None, **kwargs):
        super().__init__(master, **kwargs)
        self.config(bg='lightgrey')