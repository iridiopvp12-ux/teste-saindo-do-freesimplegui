import customtkinter as ctk
from typing import Optional, Tuple, List
from app.config import ConfigLoader
from app.auth import AuthManager
from app.gui_utils import popup_error, popup_ok

class LoginWindow(ctk.CTk):
    """Janela de Login usando CustomTkinter."""
    
    def __init__(self, config: ConfigLoader, auth_manager: AuthManager):
        super().__init__()
        
        self.config = config
        self.auth_manager = auth_manager
        
        # Variáveis de retorno
        self.username_result: Optional[str] = None
        self.permissions_result: List[str] = []
        self.success = False

        # Configuração da Janela
        self.title("VM Contadores - Acesso")
        self.geometry("400x450")
        self.resizable(False, False)
        
        # Centraliza a janela (Truque simples)
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x = (screen_width - 400) // 2
        y = (screen_height - 450) // 2
        self.geometry(f"400x450+{x}+{y}")

        self._build_layout()

    def _build_layout(self):
        # Frame Principal para centralizar tudo
        self.main_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.main_frame.pack(expand=True, fill="both", padx=20, pady=20)

        # Título
        self.label_title = ctk.CTkLabel(
            self.main_frame, 
            text="VM CONTADORES", 
            font=("Segoe UI", 24, "bold"),
            text_color=self.config.theme_definition.get("TEXT", "#E0E0E0")
        )
        self.label_title.pack(pady=(40, 5))
        
        self.label_subtitle = ctk.CTkLabel(
            self.main_frame, 
            text="Acesso ao Sistema", 
            font=("Segoe UI", 14)
        )
        self.label_subtitle.pack(pady=(0, 30))

        # Campos
        self.entry_user = ctk.CTkEntry(
            self.main_frame, 
            placeholder_text="Usuário",
            width=250,
            height=40
        )
        self.entry_user.pack(pady=10)

        self.entry_pass = ctk.CTkEntry(
            self.main_frame, 
            placeholder_text="Senha",
            show="*",
            width=250,
            height=40
        )
        self.entry_pass.pack(pady=10)
        # Bind do Enter para login
        self.entry_pass.bind("<Return>", lambda event: self._on_login())

        # Botões
        self.btn_login = ctk.CTkButton(
            self.main_frame, 
            text="ENTRAR", 
            command=self._on_login,
            width=250,
            height=40,
            fg_color="#007ACC", 
            hover_color="#005A9E",
            font=("Segoe UI", 12, "bold")
        )
        self.btn_login.pack(pady=(20, 10))

        self.btn_exit = ctk.CTkButton(
            self.main_frame, 
            text="Sair", 
            command=self._on_exit,
            width=100,
            fg_color="#6C757D",
            hover_color="#5A6268"
        )
        self.btn_exit.pack(pady=10)

    def _on_login(self):
        user = self.entry_user.get()
        password = self.entry_pass.get()

        if not user:
            popup_error("Nome de usuário é obrigatório.")
            return

        # Lógica de primeiro acesso (igual ao original)
        is_first_setup = (
            user.lower() == self.config.admin_user and
            self.auth_manager.get_user_data(user)["password"] == "temp_placeholder"
        )

        if is_first_setup and not password:
            popup_error("Primeiro login do Admin. Defina uma senha.", "Configuração Inicial")
            return

        success, username, permissions = self.auth_manager.authenticate(user, password)

        if success:
            self.username_result = username
            self.permissions_result = permissions
            self.success = True
            if is_first_setup:
                popup_ok(f"Bem-vindo, {username}!\nSenha definida.", "Configuração Inicial")
            self.destroy() # Fecha a janela e encerra o mainloop
        else:
            popup_error("Usuário ou Senha inválidos.")

    def _on_exit(self):
        self.username_result = None
        self.destroy()

    def run(self) -> Tuple[Optional[str], List[str]]:
        self.mainloop()
        return self.username_result, self.permissions_result