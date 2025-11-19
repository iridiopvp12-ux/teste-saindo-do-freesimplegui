import customtkinter as ctk
import os
import subprocess
import platform
from pathlib import Path
import sys
from typing import Any, Optional, TYPE_CHECKING # <--- CORREÇÃO: Importando Any aqui

from app.config import ConfigLoader
# Importaremos a AdminWindow migrada logo abaixo
from app.ui.admin_window import AdminWindow 
from app.gui_utils import popup_error, popup_ok

# Bloco para evitar importação circular apenas para checagem de tipos
if TYPE_CHECKING:
    from app.app_controller import AppController

class AdminMenuWindow(ctk.CTkToplevel):
    """Janela de Menu Administrativo (CustomTkinter)."""

    def __init__(self, parent, config: ConfigLoader, username: str):
        super().__init__(parent)
        self.config = config
        self.username = username
        
        # Configurações da Janela
        self.title("Painel Administrativo")
        self.geometry("500x400")
        self.resizable(False, False)
        
        # Torna a janela modal (foca nela e bloqueia a de trás)
        self.transient(parent)
        self.grab_set()
        
        self._build_layout()
        
        # Centralizar na tela
        self.update_idletasks()
        try:
            x = (self.winfo_screenwidth() - self.winfo_reqwidth()) // 2
            y = (self.winfo_screenheight() - self.winfo_reqheight()) // 2
            self.geometry(f"+{x}+{y}")
        except Exception:
            pass # Falha silenciosa se não conseguir centralizar

    def _get_log_folder_path(self) -> Path:
        # Tenta pegar do config, senão usa o padrão hardcoded (legado)
        if self.config.log_directory_path:
            return Path(self.config.log_directory_path)
        return Path(r"\\srv-dc02\Documentos\contratos e alterações\Fiscal\Arquivos fiscais\Logs Automatizador")

    def _open_log_folder(self) -> None:
        try:
            log_folder = self._get_log_folder_path()
            if not log_folder.exists():
                popup_error(f"Pasta não encontrada ou sem acesso:\n{log_folder}")
                return

            if platform.system() == "Windows":
                os.startfile(log_folder)
            elif platform.system() == "Darwin":
                subprocess.run(['open', str(log_folder)])
            else:
                subprocess.run(['xdg-open', str(log_folder)])
        except Exception as e:
            popup_error(f"Erro ao abrir pasta: {e}")

    def _build_layout(self):
        # Container Principal
        self.frame = ctk.CTkFrame(self)
        self.frame.pack(expand=True, fill="both", padx=20, pady=20)

        # Título
        self.lbl_title = ctk.CTkLabel(
            self.frame, 
            text="Administração", 
            font=("Segoe UI", 22, "bold")
        )
        self.lbl_title.pack(pady=(30, 30))

        # Botão Usuários
        self.btn_users = ctk.CTkButton(
            self.frame,
            text="Gerenciar Usuários",
            command=self._open_user_manager,
            height=50,
            font=("Segoe UI", 14, "bold"),
            fg_color="#17A2B8", hover_color="#138496"
        )
        self.btn_users.pack(fill="x", padx=50, pady=10)

        # Botão Logs
        self.btn_logs = ctk.CTkButton(
            self.frame,
            text="Abrir Pasta de Logs",
            command=self._open_log_folder,
            height=50,
            font=("Segoe UI", 14, "bold"),
            fg_color="#17A2B8", hover_color="#138496"
        )
        self.btn_logs.pack(fill="x", padx=50, pady=10)

        # Botão Voltar
        self.btn_back = ctk.CTkButton(
            self.frame,
            text="Voltar",
            command=self.destroy,
            fg_color="#6C757D", hover_color="#5A6268"
        )
        self.btn_back.pack(pady=(40, 20))

    def _open_user_manager(self):
        # Abre a janela de gestão de usuários (modal sobre modal)
        win = AdminWindow(self, self.config)
        self.wait_window(win) # Espera fechar

    def run(self):
        # Mantém compatibilidade com o controller antigo que chama .run()
        self.wait_window(self)