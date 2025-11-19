import customtkinter as ctk
from typing import List, Any
import sys
from app.config import ConfigLoader
from app.gui_utils import popup_error

class MenuWindow(ctk.CTk):
    """Menu Principal Moderno (Layout Estável)."""

    def __init__(self, config: ConfigLoader, username: str, permissions: List[str]):
        super().__init__()
        self.config = config
        self.username = username
        self.user_permissions = permissions
        self.logout_requested = False
        self.selected_tool_key = None 

        # --- CORES ---
        self.COLOR_BG = "#121212"
        self.COLOR_CARD = "#1F1F1F"
        self.COLOR_CARD_HOVER = "#2A2A2A"
        self.COLOR_TEXT_MAIN = "#FFFFFF"
        self.COLOR_TEXT_SUB = "#B0B0B0"
        self.COLOR_ACCENT = "#007ACC" 

        self.card_definitions = [
            {'key': '-ANALISADOR-', 'title': 'Analisador Fiscal', 'desc': 'Conciliação SPED vs XML\ne Relatórios.', 'perm': 'run_analysis', 'accent': '#3498DB', 'icon': '📊'},
            {'key': '-FILTRO_SPED-', 'title': 'Filtro Sped', 'desc': 'Gerar novos arquivos SPED\nfiltrados por período.', 'perm': 'run_filtro_sped', 'accent': '#E67E22', 'icon': '🔍'},
            {'key': '-EXTRATOR_CHAVES-', 'title': 'Extrator de Chaves', 'desc': 'Extrair chaves de acesso\nde notas de entrada.', 'perm': 'run_key_extractor', 'accent': '#27AE60', 'icon': '🔑'},
        ]
        
        if 'manage_users' in self.user_permissions or 'view_logs' in self.user_permissions:
            self.card_definitions.append({'key': '-ADMIN_MENU-', 'title': 'Administração', 'desc': 'Gestão de usuários e logs.', 'perm': None, 'accent': '#95A5A6', 'icon': '⚙️'})
        
        if 'admin' in self.user_permissions:
             self.card_definitions.append({'key': '-ADMIN_EMPRESAS-', 'title': 'Gerenciar Empresas', 'desc': 'Cadastros e Regras.', 'perm': None, 'accent': '#9B59B6', 'icon': '🏢'})

        # Config Janela
        self.title("VM Contadores - Hub")
        self.geometry("1100x700")
        self.minsize(900, 600)
        self.configure(fg_color=self.COLOR_BG)
        
        # Centralizar
        self.update_idletasks()
        try:
            x = (self.winfo_screenwidth() - 1100) // 2
            y = (self.winfo_screenheight() - 700) // 2
            self.geometry(f"+{x}+{y}")
        except: pass

        self._build_layout()

    def _build_layout(self):
        # Grid Principal: Header fixo no topo, Conteúdo expande
        self.grid_rowconfigure(0, weight=0) # Header
        self.grid_rowconfigure(1, weight=0) # Título Secção
        self.grid_rowconfigure(2, weight=1) # Cards (Expande)
        self.grid_columnconfigure(0, weight=1)

        # 1. HEADER
        self.header_frame = ctk.CTkFrame(self, height=70, fg_color="transparent", corner_radius=0)
        self.header_frame.grid(row=0, column=0, sticky="ew", padx=40, pady=(25, 10))

        self.lbl_logo = ctk.CTkLabel(self.header_frame, text="VM CONTADORES", font=("Segoe UI", 26, "bold"), text_color=self.COLOR_ACCENT)
        self.lbl_logo.pack(side="left")
        
        self.btn_logout = ctk.CTkButton(self.header_frame, text="Sair", command=self._on_logout, width=90, height=32,
                                        fg_color="transparent", border_width=1, border_color="#C0392B", text_color="#C0392B", hover_color="#381818")
        self.btn_logout.pack(side="right", padx=(20, 0))

        self.lbl_welcome = ctk.CTkLabel(self.header_frame, text=f"Olá, {self.username.capitalize()}", font=("Segoe UI", 16), text_color=self.COLOR_TEXT_SUB)
        self.lbl_welcome.pack(side="right")

        # 2. TÍTULO SECÇÃO
        self.lbl_subtitle = ctk.CTkLabel(self, text="Ferramentas Disponíveis", font=("Segoe UI", 20, "bold"), text_color=self.COLOR_TEXT_MAIN)
        self.lbl_subtitle.grid(row=1, column=0, sticky="w", padx=40, pady=(10, 10))

        # 3. ÁREA DE CARTÕES (Scrollable)
        self.scroll_frame = ctk.CTkScrollableFrame(self, fg_color="transparent", corner_radius=0)
        self.scroll_frame.grid(row=2, column=0, sticky="nsew", padx=20, pady=(0, 20))
        
        # *** CORREÇÃO DO GRID: Configurar colunas DO SCROLL FRAME ***
        self.scroll_frame.grid_columnconfigure(0, weight=1) # Coluna 1 expande
        self.scroll_frame.grid_columnconfigure(1, weight=1) # Coluna 2 expande

        row, col = 0, 0
        for card in self.card_definitions:
            perm = card.get('perm')
            if not perm or perm in self.user_permissions:
                self._create_card(self.scroll_frame, card, row, col)
                col += 1
                if col > 1: # 2 Colunas
                    col = 0; row += 1

    def _create_card(self, parent, data, r, c):
        accent = data.get('accent', self.COLOR_ACCENT)
        
        # Cartão
        card = ctk.CTkFrame(parent, fg_color=self.COLOR_CARD, corner_radius=12, border_width=1, border_color="#2A2A2A")
        card.grid(row=r, column=c, padx=15, pady=15, sticky="nsew", ipady=10) # ipady garante altura interna
        
        # Faixa lateral
        strip = ctk.CTkFrame(card, width=6, fg_color=accent, corner_radius=6)
        strip.pack(side="left", fill="y", padx=(0, 15)) 
        
        # Conteúdo
        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(side="left", fill="both", expand=True, pady=15, padx=5)
        
        # Ícone e Título
        ctk.CTkLabel(content, text=f"{data['icon']}  {data['title']}", font=("Segoe UI", 18, "bold"), text_color=self.COLOR_TEXT_MAIN, anchor="w").pack(fill="x")
        
        # Descrição
        ctk.CTkLabel(content, text=data['desc'], font=("Segoe UI", 13), text_color=self.COLOR_TEXT_SUB, anchor="w", justify="left").pack(fill="x", pady=(5, 10))
        
        # Botão Ação
        btn = ctk.CTkButton(card, text="ACESSAR ➔", width=110, height=35, fg_color="transparent", border_width=1, border_color=accent, text_color=accent, hover_color="#333333",
                            command=lambda k=data['key']: self._on_tool_click(k))
        btn.pack(side="right", padx=25)

        # Efeitos de Hover
        def on_enter(e): card.configure(fg_color=self.COLOR_CARD_HOVER, border_color=accent)
        def on_leave(e): card.configure(fg_color=self.COLOR_CARD, border_color="#2A2A2A")
        
        for w in [card, content, strip]:
            w.bind("<Enter>", on_enter)
            w.bind("<Leave>", on_leave)
            w.bind("<Button-1>", lambda e, k=data['key']: self._on_tool_click(k))

    def _on_tool_click(self, key):
        self.selected_tool_key = key
        self.destroy()

    def _on_logout(self):
        self.logout_requested = True
        self.selected_tool_key = None
        self.destroy()

    def run(self, controller) -> bool:
        self.mainloop()
        if self.selected_tool_key: return False, self.selected_tool_key 
        return self.logout_requested, None