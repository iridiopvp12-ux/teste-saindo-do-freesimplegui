import customtkinter as ctk
from tkinter import filedialog
import threading
import sys
import os
import subprocess
from pathlib import Path
from typing import List, Optional, Tuple

from app.config import ConfigLoader
from app.fiscal_logic import setup_logging, executar_analise_completa
from app.gui_utils import popup_error, popup_warning, popup_ok

class AnalyzerWindow(ctk.CTkToplevel):
    """Janela do Analisador Fiscal (Moderno)."""

    def __init__(self, config: ConfigLoader, username: str, permissions: List[str]):
        super().__init__()
        self.config = config
        self.username = username
        self.permissions = permissions
        self.report_path: Optional[Path] = None
        self.log_filename: Optional[Path] = None
        
        self.title("Analisador Fiscal")
        self.geometry("900x850")
        self.configure(fg_color="#0F172A")
        
        self.update_idletasks()
        try:
            x = (self.winfo_screenwidth() - 900) // 2
            y = (self.winfo_screenheight() - 850) // 2
            self.geometry(f"+{x}+{y}")
        except: pass

        self._build_layout()
        # Inicia log visual
        self.log_filename = setup_logging(self.config.base_path, self.txt_log, self.username)

    def _build_layout(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.scroll_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll_frame.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        self.scroll_frame.grid_columnconfigure(0, weight=1)

        # HEADER
        ctk.CTkLabel(self.scroll_frame, text="Analisador Fiscal", font=("Segoe UI", 28, "bold"), text_color="#F1F5F9").pack(pady=(10, 5))
        ctk.CTkLabel(self.scroll_frame, text="Conciliação de SPED Fiscal vs. XMLs", font=("Segoe UI", 14), text_color="#94A3B8").pack(pady=(0, 20))

        # FRAME ARQUIVOS
        self.frame_files = ctk.CTkFrame(self.scroll_frame, fg_color="#1E293B", corner_radius=10)
        self.frame_files.pack(fill="x", padx=10, pady=10, ipady=10)
        
        ctk.CTkLabel(self.frame_files, text="Arquivos Obrigatórios", font=("Segoe UI", 16, "bold"), text_color="#007ACC").pack(pady=10, padx=20, anchor="w")

        self._create_file_input(self.frame_files, "Arquivo SPED:", "entry_sped", "btn_sped", self._browse_sped)
        self._create_file_input(self.frame_files, "Pasta XMLs:", "entry_xml", "btn_xml", self._browse_xml_folder)
        self._create_file_input(self.frame_files, "Regras (Acum):", "entry_regras", "btn_regras", self._browse_regras)

        # OPÇÕES AVANÇADAS
        self.var_detalhes = ctk.BooleanVar(value=False)
        self.chk_detalhes = ctk.CTkCheckBox(self.frame_files, text="Usar Regras Detalhadas (NCM)?", variable=self.var_detalhes, command=self._toggle_detalhes)
        self.chk_detalhes.pack(pady=(20, 5), padx=20, anchor="w")

        self.frame_detalhes = ctk.CTkFrame(self.frame_files, fg_color="transparent")
        self._create_file_input(self.frame_detalhes, "Regras NCM:", "entry_ncm", "btn_ncm", self._browse_ncm)
        
        self.var_apuracao = ctk.BooleanVar(value=False)
        self.chk_apuracao = ctk.CTkCheckBox(self.frame_files, text="Gerar Apuração (Template Opcional)", variable=self.var_apuracao, command=self._toggle_apuracao)
        self.chk_apuracao.pack(pady=(5, 5), padx=20, anchor="w")

        self.frame_apuracao = ctk.CTkFrame(self.frame_files, fg_color="transparent")
        self._create_file_input(self.frame_apuracao, "Template:", "entry_template", "btn_template", self._browse_template)

        # BOTÃO START
        self.btn_start = ctk.CTkButton(self.scroll_frame, text="▶ INICIAR ANÁLISE", font=("Segoe UI", 16, "bold"), height=50,
                                       fg_color="#007ACC", hover_color="#005A9E", command=self._start_analysis)
        self.btn_start.pack(fill="x", padx=10, pady=20)
        
        if 'run_analysis' not in self.permissions:
            self.btn_start.configure(state="disabled", text="SEM PERMISSÃO", fg_color="#E74C3C")

        # LOGS E PROGRESSO
        self.txt_log = ctk.CTkTextbox(self.scroll_frame, height=150, fg_color="#0F1116", text_color="#E0E0E0", font=("Consolas", 11))
        self.txt_log.pack(fill="x", padx=10, pady=(0, 10))
        self.txt_log.configure(state="disabled")

        self.progress_bar = ctk.CTkProgressBar(self.scroll_frame, height=12)
        self.progress_bar.pack(fill="x", padx=10, pady=5)
        self.progress_bar.set(0)

        self.lbl_status = ctk.CTkLabel(self.scroll_frame, text="Status: Aguardando...", font=("Segoe UI", 12), text_color="#94A3B8")
        self.lbl_status.pack(pady=5)

        # RODAPÉ
        self.frame_footer = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
        self.frame_footer.pack(fill="x", padx=10, pady=20)
        
        self.btn_report = ctk.CTkButton(self.frame_footer, text="Abrir Relatório", state="disabled", fg_color="#27AE60", hover_color="#219150", command=self._open_report)
        self.btn_report.pack(side="left")

        self.btn_back = ctk.CTkButton(self.frame_footer, text="Voltar", fg_color="#4B5563", hover_color="#374151", command=self.destroy)
        self.btn_back.pack(side="right")

    def _create_file_input(self, parent, label, entry_attr, btn_attr, command):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(fill="x", padx=20, pady=5)
        ctk.CTkLabel(frame, text=label, width=120, anchor="e").pack(side="left", padx=(0, 10))
        entry = ctk.CTkEntry(frame, placeholder_text="Selecione...")
        entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        btn = ctk.CTkButton(frame, text="📁", width=40, command=command, fg_color="#334155", hover_color="#475569")
        btn.pack(side="right")
        setattr(self, entry_attr, entry)
        setattr(self, btn_attr, btn)

    def _browse_file(self, entry_widget, ftypes):
        path = filedialog.askopenfilename(filetypes=ftypes)
        if path:
            entry_widget.delete(0, "end")
            entry_widget.insert(0, path)

    def _browse_sped(self): self._browse_file(self.entry_sped, [("SPED", "*.txt")])
    def _browse_regras(self): self._browse_file(self.entry_regras, [("Planilhas", "*.xlsx *.xls *.csv")])
    def _browse_ncm(self): self._browse_file(self.entry_ncm, [("Excel", "*.xlsx *.xls")])
    def _browse_template(self): self._browse_file(self.entry_template, [("Excel", "*.xlsx")])
    
    def _browse_xml_folder(self):
        path = filedialog.askdirectory()
        if path:
            self.entry_xml.delete(0, "end")
            self.entry_xml.insert(0, path)

    def _toggle_detalhes(self):
        if self.var_detalhes.get(): self.frame_detalhes.pack(after=self.chk_detalhes, fill="x")
        else: self.frame_detalhes.pack_forget()

    def _toggle_apuracao(self):
        if self.var_apuracao.get(): self.frame_apuracao.pack(after=self.chk_apuracao, fill="x")
        else: self.frame_apuracao.pack_forget()

    def _start_analysis(self):
        sped, xml, regras = self.entry_sped.get(), self.entry_xml.get(), self.entry_regras.get()
        if not all([sped, xml, regras]):
            popup_warning("Preencha SPED, Pasta XML e Regras.")
            return
        
        ncm = self.entry_ncm.get() if self.var_detalhes.get() else None
        tpl = self.entry_template.get() if self.var_apuracao.get() else None

        self.btn_start.configure(state="disabled", text="PROCESSANDO...")
        self.progress_bar.set(0)
        self.lbl_status.configure(text="Iniciando...", text_color="#F1C40F")

        threading.Thread(target=executar_analise_completa, args=(
            Path(sped), Path(xml), Path(regras), self, self.username,
            self.config.cfop_sem_credito_icms, self.config.cfop_sem_credito_ipi,
            self.config.tolerancia_valor,
            Path(ncm) if ncm else None, Path(tpl) if tpl else None
        ), daemon=True).start()

    def write_event_value(self, key, value):
        self.after(0, lambda: self._handle_backend_event(key, value))

    def _handle_backend_event(self, key, value):
        if key == '-PROGRESS_UPDATE-':
            curr, total = value
            if total > 0:
                self.progress_bar.set(curr / total)
                self.lbl_status.configure(text=f"Processando XMLs... {int((curr/total)*100)}%")
        elif key == '-THREAD_DONE-':
            self.report_path, problemas = value
            color = "#2ECC71" if problemas == 0 else "#E67E22"
            self.lbl_status.configure(text="Concluído!", text_color=color)
            self.progress_bar.set(1)
            self.btn_start.configure(state="normal", text="▶ INICIAR ANÁLISE")
            self.btn_report.configure(state="normal")
            popup_ok(f"Relatório gerado:\n{self.report_path}")
        elif key == '-THREAD_ERROR-':
            self.lbl_status.configure(text="ERRO FATAL", text_color="#E74C3C")
            self.btn_start.configure(state="normal", text="▶ INICIAR ANÁLISE")
            popup_error(f"Erro: {value}")

    def _open_report(self):
        if self.report_path and self.report_path.exists():
            try: os.startfile(self.report_path)
            except: popup_error("Erro ao abrir arquivo.")

    def run(self):
        self.wait_window(self)