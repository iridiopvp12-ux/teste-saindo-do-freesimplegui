import sys
import logging
import logging.handlers
from pathlib import Path
from typing import Optional, Any
from datetime import datetime

# Tenta importar gui_utils para popups de erro, se falhar usa print
try:
    from app.gui_utils import popup_warning
except ImportError:
    def popup_warning(msg, title="Aviso"):
        print(f"[{title}] {msg}")

# --- Filtro para injetar username ---
class UsernameFilter(logging.Filter):
    """
    Filtro de log personalizado para injetar o nome de usuário 
    (armazenado globalmente) em cada registro de log.
    """
    def filter(self, record):
        # Tenta pegar o username da variável global, se não, usa "SYSTEM"
        record.username = getattr(logging, 'current_user', 'SYSTEM')
        return True

# Define o usuário padrão no início
logging.current_user = 'SYSTEM'

# --- Handler para CustomTkinter (Textbox) ---
class MultilineHandler(logging.Handler):
    """Handler para enviar logs para um CTkTextbox."""
    def __init__(self, text_widget):
        super().__init__()
        self.text_widget = text_widget

    def emit(self, record):
        msg = self.format(record) + '\n'
        
        # Função interna para atualizar a GUI com segurança
        def append():
            try:
                # Habilita edição, escreve e desabilita (para ser read-only)
                self.text_widget.configure(state="normal")
                self.text_widget.insert("end", msg)
                self.text_widget.see("end") # Autoscroll para o final
                self.text_widget.configure(state="disabled")
            except Exception:
                pass # Ignora erros se a janela já tiver sido fechada
        
        # Em CustomTkinter, atualizações simples de UI na thread principal 
        # costumam funcionar diretamente. Se der erro de thread, 
        # precisaríamos usar .after() no root.
        append()

# --- FUNÇÃO PRINCIPAL DE SETUP ---
def setup_logging(log_dir_str: Optional[str], level: str, username: str, text_widget: Any = None):
    """
    Configura o logger raiz para console, arquivo e opcionalmente um widget de texto.
    """
    # Atualiza o usuário global para o filtro
    logging.current_user = username
    
    log_level = getattr(logging, level.upper(), logging.INFO)
    
    # Formato do Log
    log_format = '%(asctime)s - [%(username)-10s] - %(levelname)-7s - %(name)s.%(funcName)s(L:%(lineno)d) - %(message)s'
    formatter = logging.Formatter(log_format)

    # Limpa handlers existentes para evitar duplicação e logs repetidos
    root_logger = logging.getLogger()
    root_logger.handlers.clear()
    root_logger.setLevel(log_level)

    # 1. Handler Console (Sempre ativo)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    console_handler.addFilter(UsernameFilter())
    root_logger.addHandler(console_handler)

    # 2. Handler Arquivo de Rede (Se configurado)
    if log_dir_str and username != "SYSTEM":
        try:
            log_dir_path = Path(log_dir_str)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            log_filename = f"{username}_{timestamp}.log"
            log_path = log_dir_path / log_filename
            
            log_path.parent.mkdir(parents=True, exist_ok=True)

            file_handler = logging.handlers.RotatingFileHandler(
                log_path, maxBytes=5*1024*1024, backupCount=3, encoding='utf-8'
            )
            file_handler.setFormatter(formatter)
            file_handler.addFilter(UsernameFilter())
            root_logger.addHandler(file_handler)
            
            logging.info(f"Log de arquivo iniciado em: {log_path}")
            
        except Exception as e:
            logging.error(f"Falha ao criar log de arquivo: {e}")
            # Não usamos popup aqui para não travar o boot se a rede estiver fora
    
    # 3. Handler Widget (Se fornecido - usado na janela de Análise/Automação)
    if text_widget:
        try:
            gui_handler = MultilineHandler(text_widget)
            gui_handler.setFormatter(formatter)
            gui_handler.addFilter(UsernameFilter())
            root_logger.addHandler(gui_handler)
        except Exception as e:
            logging.error(f"Falha ao anexar log à GUI: {e}")

    return None # Retornava o path antes, mas agora o logging é void