import customtkinter as ctk
from tkinter import filedialog
import threading
import sys
import os
import subprocess
from pathlib import Path
from datetime import date, datetime
from typing import Any

from app.config import ConfigLoader
from app.gui_utils import popup_error, popup_ok, popup_warning

# Lógica
try:
    from app.sped_filter_logic import SpedFilterLogic
except ImportError:
    SpedFilterLogic = Any

class SpedFilterWindow(ctk.CTkToplevel):
    """Filtro de SPED (Design Moderno)."""

    def __init__(self, config: ConfigLoader, username: str):
        super().__init__()
        self.config = config
        self.username = username
        self.logic = SpedFilterLogic()
        
        self.title("Filtro SPED por Período")
        self.geometry("700x550")
        self.configure(fg_color="#0F172A")
        
        # Centralizar
        self.update_idletasks()
        x = (self.winfo_screenwidth() - 700) // 2
        y = (self.winfo_screenheight() - 550) // 2
        self.geometry(f"+{x}+{y}")

        self._build_layout()

    def _build_layout(self):
        # Título
        ctk.CTkLabel(self, text="Filtro de SPED", font=("Segoe UI", 24, "bold"), text_color="#E0E0E0").pack(pady=(30, 10))
        ctk.CTkLabel(self, text="Gera um novo arquivo contendo apenas o período selecionado", font=("Segoe UI", 14), text_color="#94A3B8").pack(pady=(0, 20))

        # --- FRAME ARQUIVO ---
        frame_file = ctk.CTkFrame(self, fg_color="#1E293B")
        frame_file.pack(fill="x", padx=40, pady=10)
        ctk.CTkLabel(frame_file, text="Arquivo Original:", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=20, pady=(15, 5))
        
        sub_file = ctk.CTkFrame(frame_file, fg_color="transparent")
        sub_file.pack(fill="x", padx=20, pady=(0, 15))
        
        self.entry_file = ctk.CTkEntry(sub_file, placeholder_text="Selecione o .txt do SPED")
        self.entry_file.pack(side="left", fill="x", expand=True, padx=(0, 10))
        ctk.CTkButton(sub_file, text="📁", width=40, command=self._browse_file, fg_color="#334155").pack(side="right")

        # --- FRAME DATAS ---
        frame_dates = ctk.CTkFrame(self, fg_color="#1E293B")
        frame_dates.pack(fill="x", padx=40, pady=10)
        ctk.CTkLabel(frame_dates, text="Período de Corte (DD/MM/AAAA):", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=20, pady=(15, 5))
        
        sub_dates = ctk.CTkFrame(frame_dates, fg_color="transparent")
        sub_dates.pack(fill="x", padx=20, pady=(0, 15))
        
        self.entry_start = ctk.CTkEntry(sub_dates, placeholder_text="Início (ex: 01/10/2023)")
        self.entry_start.pack(side="left", fill="x", expand=True, padx=(0, 10))
        
        self.entry_end = ctk.CTkEntry(sub_dates, placeholder_text="Fim (ex: 31/10/2023)")
        self.entry_end.pack(side="left", fill="x", expand=True, padx=(0, 0))

        # --- AÇÃO ---
        self.btn_run = ctk.CTkButton(self, text="FILTRAR AGORA", height=50, font=("Segoe UI", 16, "bold"), 
                                     fg_color="#E67E22", hover_color="#D35400", command=self._start)
        self.btn_run.pack(fill="x", padx=40, pady=30)

        # --- PROGRESSO ---
        self.progress = ctk.CTkProgressBar(self)
        self.progress.pack(fill="x", padx=40, pady=(0, 5))
        self.progress.set(0)
        
        self.lbl_status = ctk.CTkLabel(self, text="Aguardando...", text_color="#94A3B8")
        self.lbl_status.pack(pady=5)

    def _browse_file(self):
        f = filedialog.askopenfilename(filetypes=[("Texto", "*.txt")])
        if f: 
            self.entry_file.delete(0, "end")
            self.entry_file.insert(0, f)

    def _start(self):
        path = self.entry_file.get()
        dt_ini_str = self.entry_start.get()
        dt_fim_str = self.entry_end.get()

        if not all([path, dt_ini_str, dt_fim_str]):
            popup_warning("Preencha todos os campos.")
            return

        try:
            dt_ini = datetime.strptime(dt_ini_str, "%d/%m/%Y").date()
            dt_fim = datetime.strptime(dt_fim_str, "%d/%m/%Y").date()
        except ValueError:
            popup_error("Datas inválidas. Use o formato DD/MM/AAAA (ex: 01/01/2025)")
            return

        if dt_fim < dt_ini:
            popup_error("Data final menor que a inicial.")
            return

        # Onde salvar?
        save_path = filedialog.asksaveasfilename(defaultextension=".txt", initialfile=f"SPED_FILTRADO.txt")
        if not save_path: return

        # UI Updates
        self.btn_run.configure(state="disabled", text="PROCESSANDO...")
        self.lbl_status.configure(text="Lendo arquivo...")
        self.progress.set(0)

        # Thread
        threading.Thread(target=self._run_logic, args=(path, save_path, dt_ini, dt_fim), daemon=True).start()

    def _run_logic(self, inp, out, ini, fim):
        def cb(pct):
            self.write_event_value('-UPDATE-', pct)
        
        try:
            success, msg = self.logic.filter_sped_by_date(inp, out, ini, fim, progress_callback=cb)
            self.write_event_value('-DONE-', (success, msg))
        except Exception as e:
            self.write_event_value('-DONE-', (False, str(e)))

    # --- Compatibilidade ---
    def write_event_value(self, key, value):
        self.after(0, lambda: self._handle_event(key, value))

    def _handle_event(self, key, value):
        if key == '-UPDATE-':
            self.progress.set(value / 100)
            self.lbl_status.configure(text=f"Processando... {value}%")
        elif key == '-DONE-':
            success, msg = value
            self.btn_run.configure(state="normal", text="FILTRAR AGORA")
            if success:
                self.progress.set(1)
                self.lbl_status.configure(text="Concluído!", text_color="#2ECC71")
                popup_ok(msg)
            else:
                self.lbl_status.configure(text="Erro", text_color="#E74C3C")
                popup_error(msg)

    def run(self):
        self.wait_window(self)