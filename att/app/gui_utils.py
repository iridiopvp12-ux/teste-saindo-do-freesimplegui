import customtkinter as ctk
from tkinter import messagebox

def popup_error(message, title="Erro"):
    """Exibe um popup de erro nativo."""
    messagebox.showerror(title=title, message=message)

def popup_ok(message, title="Sucesso"):
    """Exibe um popup de info nativo."""
    messagebox.showinfo(title=title, message=message)

def popup_yes_no(message, title="Confirmação"):
    """Retorna 'Yes' ou 'No'."""
    response = messagebox.askyesno(title=title, message=message)
    return 'Yes' if response else 'No'

def popup_warning(message, title="Aviso"):
    """Exibe um popup de aviso."""
    messagebox.showwarning(title=title, message=message)