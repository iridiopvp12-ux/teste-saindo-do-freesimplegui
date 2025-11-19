import sys
import logging
import traceback
from app.config import ConfigLoader
from app.auth import AuthManager
from app.logging_config import setup_logging
from app.gui_utils import popup_error, popup_warning

# JANELAS MODERNAS (CustomTkinter)
from app.ui.login_window import LoginWindow
from app.ui.menu_window import MenuWindow
from app.ui.analyzer_window import AnalyzerWindow
from app.ui.sped_filter_window import SpedFilterWindow
from app.ui.keys_extractor_window import KeysExtractorWindow
# Empresa Cadastro ainda pode ser importado se foi migrado ou mantido híbrido
# from app.ui import empresa_cadastro_window

class AppController:
    def __init__(self, config: ConfigLoader):
        self.config = config
        self.logged_in_user = None
        self.user_permissions = []
        try:
            self.authenticator = AuthManager(self.config.db_usuarios_path, self.config.admin_user)
        except Exception as e:
            logging.critical(f"Erro Auth: {e}")

    def run(self):
        if not self.config: return
        try:
            while True:
                login = LoginWindow(self.config, self.authenticator)
                username, perms = login.run()

                if not username: break 

                self.logged_in_user = username
                self.user_permissions = perms
                setup_logging(self.config.log_directory_path, self.config.log_level, username)

                while True:
                    menu = MenuWindow(self.config, self.logged_in_user, self.user_permissions)
                    logout, tool_key = menu.run(self)

                    if logout:
                        setup_logging(self.config.log_directory_path, self.config.log_level, "SYSTEM")
                        break
                    
                    if tool_key:
                        self._launch_tool(tool_key)
                    else:
                        sys.exit(0)

        except Exception as e:
            logging.critical(f"Erro Fatal Controller: {e}", exc_info=True)
            popup_error(f"Erro Fatal: {e}")
            sys.exit(1)

    def _launch_tool(self, key):
        try:
            if key == '-ANALISADOR-':
                if 'run_analysis' in self.user_permissions:
                    AnalyzerWindow(self.config, self.logged_in_user, self.user_permissions).run()
                else: popup_error("Sem permissão.")
            
            elif key == '-FILTRO_SPED-':
                if 'run_filtro_sped' in self.user_permissions:
                    SpedFilterWindow(self.config, self.logged_in_user).run()
                else: popup_error("Sem permissão.")
            
            elif key == '-EXTRATOR_CHAVES-':
                if 'run_key_extractor' in self.user_permissions:
                    KeysExtractorWindow(self.config, self.logged_in_user).run()
                else: popup_error("Sem permissão.")
            
            elif key == '-ADMIN_EMPRESAS-':
                # Se ainda não migrou empresa_cadastro, avise ou tente abrir a antiga
                popup_warning("Módulo de Empresas em manutenção para novo design.")
            
            else:
                popup_warning(f"Ferramenta {key} não encontrada.")

        except Exception as e:
            logging.error(f"Erro ferramenta {key}: {e}", exc_info=True)
            popup_error(f"Erro ao abrir: {e}")