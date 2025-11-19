import sys
import os
import customtkinter as ctk
from pathlib import Path
import json
import traceback
import shutil  
import logging
from typing import Optional 

# --- Configuração Global do CustomTkinter ---
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

APP_NAME = "MeuAppFiscal" 

def get_app_data_path() -> Path:
    """
    Retorna o caminho para a pasta de dados do aplicativo em AppData\\Roaming.
    Cria a pasta se ela não existir.
    """
    try:
        app_data_dir = Path(os.environ['APPDATA']) / APP_NAME
        app_data_dir.mkdir(parents=True, exist_ok=True)
        return app_data_dir
    except Exception as e:
        print(f"Erro Crítico ao criar diretório de dados: {e}")
        sys.exit(1)

def get_resource_path(relative_path: str) -> Path:
    try:
        if getattr(sys, 'frozen', False):
            base_path = Path(sys._MEIPASS)
        else:
            base_path = Path(__file__).resolve().parent
        
        return base_path / relative_path
    except Exception as e:
        print(f"Erro Crítico ao buscar recurso: {e}")
        sys.exit(1)

# Definição de caminhos
DATA_PATH = get_app_data_path()
db_usuarios_path = DATA_PATH / 'database_usuarios.json'
db_empresas_path = DATA_PATH / 'database.db'
config_path = get_resource_path('config.json')

if not getattr(sys, 'frozen', False):
    sys.path.insert(0, str(Path(__file__).resolve().parent))

# Importações seguras
try:
    from app.config import ConfigLoader
    from app.logging_config import setup_logging
    # Tenta importar popup_error, se falhar define um print simples
    try:
        from app.gui_utils import popup_error
    except ImportError:
        def popup_error(msg): print(f"ERRO FATAL: {msg}")

except ImportError as e:
    print(f"Erro fatal de importação inicial: {e}")
    sys.exit(1)

# Carregamento de Configuração e Log
try:
    config_obj = ConfigLoader(
        config_path=config_path,
        db_usuarios_path=db_usuarios_path,
        icons_path=None, 
        base_path=DATA_PATH,
        db_empresas_path=db_empresas_path
    )
    setup_logging(config_obj.log_directory_path, config_obj.log_level, "SYSTEM")

except Exception as e:
    logging.basicConfig(level=logging.ERROR)
    logging.critical(f"Falha crítica na configuração: {e}\n{traceback.format_exc()}")
    popup_error(f"Erro fatal na configuração: {e}")
    sys.exit(1)

def initialize_data_files():
    # --- database_usuarios.json ---
    if not db_usuarios_path.exists():
        logging.info(f"'database_usuarios.json' não encontrado. Copiando versão mestre...")
        try:
            master_db_user = get_resource_path('database_usuarios.json')
            shutil.copy2(master_db_user, db_usuarios_path)
        except Exception as e:
            logging.critical(f"Erro fatal ao copiar 'database_usuarios.json': {e}", exc_info=True)
            popup_error(f"Erro de instalação (DB Usuários): {e}")
            sys.exit(1)

    # --- database.db ---
    if not db_empresas_path.exists():
        logging.info(f"'database.db' não encontrado. Copiando versão mestre...")
        try:
            master_db = get_resource_path('database.db')
            shutil.copy2(master_db, db_empresas_path)
        except Exception as e:
            logging.critical(f"Erro fatal ao copiar 'database.db': {e}", exc_info=True)
            popup_error(f"Erro de instalação (DB Empresas): {e}")
            sys.exit(1)

try:
    from app.app_controller import AppController
    from app import empresa_logic
except ImportError as e:
    logging.critical(f"Erro fatal imports principais: {e}\n{traceback.format_exc()}", exc_info=True)
    popup_error(f"Erro fatal imports principais: {e}")
    sys.exit(1)

if __name__ == "__main__":
    config = None
    try:
        logging.info("Aplicação 'MeuAppFiscal' iniciada (CustomTkinter).")
        initialize_data_files()
        config = config_obj 
        empresa_logic.inicializar_banco(config.db_empresas_path)
        
        controller = AppController(config)
        controller.run()

    except Exception as e:
        logging.critical(f"Erro inesperado: {e}", exc_info=True)
        popup_error(f"Erro fatal não tratado: {e}")
        sys.exit(1)