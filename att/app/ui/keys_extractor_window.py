import customtkinter as ctk
from tkinter import filedialog
import threading
from typing import Any
from app.config import ConfigLoader
from app.gui_utils import popup_error, popup_ok, popup_warning

try:
    from app.keys_extractor_logic import KeysExtractorLogic
except ImportError:
    KeysExtractorLogic = Any

class KeysExtractorWindow(ctk.CTkToplevel):
    """Extrator de Chaves (Moderno)."""

    def __init__(self, config: ConfigLoader, username: str):
        super().__init__()
        self.config = config
        self.logic = KeysExtractorLogic()
        
        self.title("Extrator de Chaves")
        self.geometry("600x450")
        self.configure(fg_color="#0F172A")
        
        self._build_layout()
        self.update_idletasks()
        try:
            x = (self.winfo_screenwidth() - 600) // 2
            y = (self.winfo_screenheight() - 450) // 2
            self.geometry(f"+{x}+{y}")
        except: pass

    def _build_layout(self):
        self.grid_columnconfigure(0, weight=1)
        
        ctk.CTkLabel(self, text="Extrator de Chaves", font=("Segoe UI", 24, "bold"), text_color="#E0E0E0").pack(pady=(40, 10))
        ctk.CTkLabel(self, text="Extrai apenas chaves de ENTRADA do SPED", font=("Segoe UI", 14), text_color="#94A3B8").pack(pady=(0, 30))

        # Arquivo
        frame = ctk.CTkFrame(self, fg_color="#1E293B")
        frame.pack(fill="x", padx=40, pady=10)
        ctk.CTkLabel(frame, text="Arquivo SPED:", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=20, pady=(15, 5))
        
        sub = ctk.CTkFrame(frame, fg_color="transparent")
        sub.pack(fill="x", padx=20, pady=(0, 15))
        
        self.entry_file = ctk.CTkEntry(sub, placeholder_text="Selecione o arquivo...")
        self.entry_file.pack(side="left", fill="x", expand=True, padx=(0, 10))
        ctk.CTkButton(sub, text="📁", width=40, command=self._browse, fg_color="#334155").pack(side="right")

        # Botão
        self.btn_run = ctk.CTkButton(self, text="EXTRAIR AGORA", height=50, font=("Segoe UI", 16, "bold"), 
                                     fg_color="#27AE60", hover_color="#219150", command=self._start)
        self.btn_run.pack(fill="x", padx=40, pady=30)

        # Progresso
        self.progress = ctk.CTkProgressBar(self)
        self.progress.pack(fill="x", padx=40)
        self.progress.set(0)
        self.lbl_status = ctk.CTkLabel(self, text="Aguardando...", text_color="#94A3B8")
        self.lbl_status.pack(pady=5)

    def _browse(self):
        f = filedialog.askopenfilename(filetypes=[("SPED", "*.txt")])
        if f: self.entry_file.delete(0, "end"); self.entry_file.insert(0, f)

    def _start(self):
        path = self.entry_file.get()
        if not path:
            popup_warning("Selecione um arquivo.")
            return
            
        save_path = filedialog.asksaveasfilename(defaultextension=".txt", initialfile="chaves_extraidas.txt")
        if not save_path: return

        self.btn_run.configure(state="disabled", text="EXTRAINDO...")
        self.lbl_status.configure(text="Processando...", text_color="#F1C40F")
        self.progress.set(0)

        threading.Thread(target=self._run_thread, args=(path, save_path), daemon=True).start()

    def _run_thread(self, inp, out):
        def cb(pct): self.write_event_value('-UPDATE-', pct)
        try:
            ok, msg = self.logic.extract_keys(inp, out, cb)
            self.write_event_value('-DONE-', (ok, msg))
        except Exception as e:
            self.write_event_value('-DONE-', (False, str(e)))

    def write_event_value(self, key, value):
        self.after(0, lambda: self._handle(key, value))

    def _handle(self, key, val):
        if key == '-UPDATE-':
            self.progress.set(val / 100)
            self.lbl_status.configure(text=f"Lendo... {val}%")
        elif key == '-DONE-':
            ok, msg = val
            self.btn_run.configure(state="normal", text="EXTRAIR AGORA")
            if ok:
                self.progress.set(1)
                self.lbl_status.configure(text="Concluído!", text_color="#2ECC71")
                popup_ok(msg)
            else:
                self.lbl_status.configure(text="Erro", text_color="#E74C3C")
                popup_error(msg)

    def run(self):
        self.wait_window(self)