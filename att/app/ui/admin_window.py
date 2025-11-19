import customtkinter as ctk
from typing import Optional, Dict
import traceback
from pathlib import Path

from app.config import ConfigLoader
from app.auth import AuthManager, AVAILABLE_PERMISSIONS
from app.gui_utils import popup_error, popup_ok, popup_yes_no

class AdminWindow(ctk.CTkToplevel):
    """Interface para gerenciar usuários (CustomTkinter)."""

    def __init__(self, parent, config: ConfigLoader):
        super().__init__(parent)
        self.config = config
        
        # Inicializa AuthManager
        try:
            self.auth_manager = AuthManager(self.config.db_usuarios_path, self.config.admin_user)
        except Exception as e:
            popup_error(f"Erro ao carregar AuthManager: {e}")
            self.destroy()
            return

        self.selected_user: Optional[str] = None
        
        # Config Janela
        self.title("Gerenciar Usuários - VM Contadores")
        self.geometry("850x600")
        
        # Modal
        self.transient(parent)
        self.grab_set()
        
        self._build_layout()
        self._refresh_user_list()
        
        # Centralizar
        self.update_idletasks()
        try:
            x = (self.winfo_screenwidth() - self.winfo_reqwidth()) // 2
            y = (self.winfo_screenheight() - self.winfo_reqheight()) // 2
            self.geometry(f"+{x}+{y}")
        except: pass


    def _build_layout(self):
        # Divide a tela em Esquerda (Lista) e Direita (Detalhes)
        self.grid_columnconfigure(0, weight=1) # Coluna da esquerda menor
        self.grid_columnconfigure(1, weight=2) # Coluna da direita maior
        self.grid_rowconfigure(0, weight=1)

        # --- ESQUERDA: Lista de Usuários ---
        self.frame_list = ctk.CTkFrame(self, corner_radius=0)
        self.frame_list.grid(row=0, column=0, sticky="nsew", padx=(0, 2), pady=0)

        self.lbl_list = ctk.CTkLabel(self.frame_list, text="Usuários Cadastrados", font=("Segoe UI", 16, "bold"))
        self.lbl_list.pack(pady=(20, 10))

        # Scrollable Frame simulando Listbox
        self.scroll_users = ctk.CTkScrollableFrame(self.frame_list, fg_color="transparent")
        self.scroll_users.pack(expand=True, fill="both", padx=10, pady=5)
        
        self.btn_new = ctk.CTkButton(
            self.frame_list, text="+ Novo Usuário", 
            command=self._reset_form,
            fg_color="#28A745", hover_color="#218838",
            height=40
        )
        self.btn_new.pack(pady=20, padx=20, fill="x")

        # --- DIREITA: Formulário ---
        self.frame_form = ctk.CTkFrame(self, corner_radius=0, fg_color=("gray90", "gray20")) # Cor levemente diferente
        self.frame_form.grid(row=0, column=1, sticky="nsew")

        self.lbl_details = ctk.CTkLabel(self.frame_form, text="Detalhes do Usuário", font=("Segoe UI", 20, "bold"))
        self.lbl_details.pack(pady=(20, 20))

        # Campos de Texto
        self.entry_user = ctk.CTkEntry(self.frame_form, placeholder_text="Nome de Usuário", height=35)
        self.entry_user.pack(pady=5, padx=40, fill="x")

        self.entry_pass = ctk.CTkEntry(self.frame_form, placeholder_text="Nova Senha", show="*", height=35)
        self.entry_pass.pack(pady=5, padx=40, fill="x")

        self.entry_confirm = ctk.CTkEntry(self.frame_form, placeholder_text="Confirmar Senha", show="*", height=35)
        self.entry_confirm.pack(pady=5, padx=40, fill="x")

        # --- Permissões (Checkboxes) ---
        self.lbl_perms = ctk.CTkLabel(self.frame_form, text="Permissões de Acesso:", font=("Segoe UI", 14, "bold"))
        self.lbl_perms.pack(pady=(20, 5), anchor="w", padx=40)

        self.perms_vars: Dict[str, ctk.BooleanVar] = {} 
        
        # Frame scrollavel apenas para as permissões (caso tenha muitas)
        self.scroll_perms = ctk.CTkScrollableFrame(self.frame_form, height=200, fg_color="transparent")
        self.scroll_perms.pack(fill="x", padx=30, pady=5)

        for key, desc in sorted(AVAILABLE_PERMISSIONS.items(), key=lambda x: x[1]):
            var = ctk.BooleanVar()
            chk = ctk.CTkCheckBox(self.scroll_perms, text=desc, variable=var, font=("Segoe UI", 12))
            chk.pack(anchor="w", pady=5)
            self.perms_vars[key] = var

        # Botões de Ação (Salvar / Excluir)
        self.frame_actions = ctk.CTkFrame(self.frame_form, fg_color="transparent")
        self.frame_actions.pack(pady=30, fill="x", padx=40)

        self.btn_save = ctk.CTkButton(
            self.frame_actions, text="Salvar Alterações", command=self._save_user,
            fg_color="#007ACC", hover_color="#005A9E", height=40
        )
        self.btn_save.pack(side="left", expand=True, fill="x", padx=5)

        self.btn_delete = ctk.CTkButton(
            self.frame_actions, text="Excluir Usuário", command=self._delete_user,
            fg_color="#DC3545", hover_color="#C82333", height=40,
            state="disabled"
        )
        self.btn_delete.pack(side="right", expand=True, fill="x", padx=5)

    def _refresh_user_list(self):
        """Recria os botões na lista lateral."""
        # Limpa widgets antigos
        for widget in self.scroll_users.winfo_children():
            widget.destroy()
        
        users = self.auth_manager.get_all_users()
        for u in users:
            # Cria um botão para cada usuário na lista
            # Usamos lambda com valor padrão para capturar a variável 'u' corretamente no loop
            btn = ctk.CTkButton(
                self.scroll_users, 
                text=u, 
                fg_color="transparent", 
                border_width=1,
                border_color=("gray70", "gray40"),
                text_color=("gray10", "gray90"),
                hover_color=("gray80", "gray30"),
                anchor="w",
                command=lambda x=u: self._load_user(x)
            )
            btn.pack(fill="x", pady=2)

    def _load_user(self, username):
        self.selected_user = username
        data = self.auth_manager.get_user_data(username)
        
        if not data:
            popup_error(f"Erro ao carregar dados de {username}.")
            return

        # Preenche campos
        self.entry_user.delete(0, "end")
        self.entry_user.insert(0, username)
        self.entry_user.configure(state="disabled") # Não pode mudar o nome de usuário existente
        
        self.entry_pass.delete(0, "end")
        self.entry_confirm.delete(0, "end")

        # Preenche permissões
        user_perms = data.get("permissions", [])
        
        # Reseta todas primeiro
        for var in self.perms_vars.values():
            var.set(False)
            
        # Marca as que o usuário tem
        for key, var in self.perms_vars.items():
            if key in user_perms:
                var.set(True)

        # Atualiza estado dos botões
        self.btn_delete.configure(state="normal")
        self.btn_save.configure(text="Atualizar Usuário")
        
        # Regra especial: Admin principal não pode ser editado totalmente nem excluído
        if username.lower() == self.config.admin_user.lower():
            self.btn_delete.configure(state="disabled")

    def _reset_form(self):
        self.selected_user = None
        
        self.entry_user.configure(state="normal")
        self.entry_user.delete(0, "end")
        self.entry_pass.delete(0, "end")
        self.entry_confirm.delete(0, "end")
        
        for var in self.perms_vars.values():
            var.set(False)
            
        self.btn_delete.configure(state="disabled")
        self.btn_save.configure(text="Criar Usuário")

    def _save_user(self):
        user = self.entry_user.get().strip()
        pwd = self.entry_pass.get()
        confirm = self.entry_confirm.get()
        
        if not user:
            popup_error("Nome de usuário obrigatório.")
            return

        # Coleta permissões marcadas
        perms = [k for k, v in self.perms_vars.items() if v.get()]

        try:
            if self.selected_user: # Edição
                self.auth_manager.update_user(
                    self.selected_user, 
                    new_password=pwd if pwd else None, 
                    permissions=perms
                )
                popup_ok(f"Usuário '{self.selected_user}' atualizado com sucesso!")
            else: # Criação
                if not pwd:
                    popup_error("Senha é obrigatória para novos usuários.")
                    return
                if pwd != confirm:
                    popup_error("As senhas não coincidem.")
                    return
                self.auth_manager.add_user(user, pwd, perms)
                popup_ok(f"Usuário '{user}' criado com sucesso!")
            
            self._refresh_user_list()
            self._reset_form()
            
        except Exception as e:
            popup_error(f"Erro ao salvar: {e}")

    def _delete_user(self):
        if not self.selected_user: return
        
        if self.selected_user.lower() == self.config.admin_user.lower():
            popup_error("Não é possível excluir o administrador principal do sistema.")
            return

        if popup_yes_no(f"Tem certeza que deseja EXCLUIR o usuário '{self.selected_user}'?\nEssa ação não pode ser desfeita.") == 'Yes':
            try:
                self.auth_manager.delete_user(self.selected_user)
                popup_ok("Usuário excluído.")
                self._refresh_user_list()
                self._reset_form()
            except Exception as e:
                popup_error(f"Erro ao excluir: {e}")

    def run(self):
        # Método de compatibilidade
        self.wait_window(self)