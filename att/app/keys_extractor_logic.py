import logging
from pathlib import Path
from typing import Callable, Optional, Tuple, Set

logger = logging.getLogger(__name__)

class KeysExtractorLogic:
    """
    Lógica para extrair chaves de acesso (NFe/CTe) de um arquivo SPED,
    filtrando apenas notas de ENTRADA (Ind. Operação = 0) e ignorando as de SAÍDA (1).
    """

    def __init__(self):
        logger.info("KeysExtractorLogic inicializado.")

    def extract_keys(self, 
                     input_path: str, 
                     output_path: str, 
                     progress_callback: Optional[Callable[[int], None]] = None
                     ) -> Tuple[bool, str]:
        """
        Lê o SPED, extrai chaves de entrada e salva em TXT.
        """
        keys_found: Set[str] = set()
        cnpj_declarante = "Desconhecido"
        lines_read = 0
        total_lines = 0
        
        # Tenta encoding padrão do SPED
        encoding = 'latin-1' 

        try:
            input_p = Path(input_path)
            output_p = Path(output_path)

            if not input_p.exists():
                raise FileNotFoundError(f"Arquivo não encontrado: {input_path}")

            # 1. Contar linhas para a barra de progresso
            if progress_callback:
                try:
                    with open(input_p, 'r', encoding=encoding, errors='ignore') as f:
                        total_lines = sum(1 for _ in f)
                except Exception:
                    total_lines = 0

            logger.info(f"Iniciando extração de chaves em: {input_p}")

            # 2. Processar arquivo linha a linha
            with open(input_p, 'r', encoding=encoding, errors='ignore') as infile:
                for line in infile:
                    lines_read += 1
                    
                    # Atualiza progresso a cada 5000 linhas para não travar a GUI
                    if progress_callback and total_lines > 0 and lines_read % 5000 == 0:
                        percent = int((lines_read / total_lines) * 100)
                        progress_callback(percent)

                    line = line.strip()
                    if not line.startswith('|') or not line.endswith('|'):
                        continue
                    
                    parts = line.split('|')
                    if len(parts) < 3: continue
                    
                    reg = parts[1]

                    # Identificar CNPJ do Declarante (Reg 0000, índice 7 geralmente)
                    if reg == '0000':
                        # Exemplo: |0000|LCOD_VER|COD_FIN|DT_INI|DT_FIN|NOME|CNPJ|...
                        if len(parts) > 7:
                            cnpj_declarante = parts[7]
                            logger.info(f"CNPJ Declarante identificado: {cnpj_declarante}")

                    # Registro C100 (NFe) ou D100 (CTe)
                    # Estrutura: |REG|IND_OPER|...
                    elif reg in ['C100', 'D100']:
                        # C100/D100: Chave geralmente está no índice 9
                        # IND_OPER (índice 2): '0' = Entrada, '1' = Saída
                        
                        if len(parts) > 9:
                            ind_oper = parts[2] # 0=Entrada, 1=Saída
                            chave = parts[9]
                            
                            # LÓGICA PRINCIPAL: 
                            # Queremos APENAS Entradas (0). Ignoramos Saídas (1).
                            if ind_oper == '0':
                                # Validação básica da chave (44 dígitos numéricos)
                                if chave and len(chave) == 44 and chave.isdigit():
                                    keys_found.add(chave)

            # 3. Salvar Arquivo TXT
            with open(output_p, 'w', encoding='utf-8') as outfile:
                for key in sorted(keys_found):
                    outfile.write(f"{key}\n")

            # Finaliza progresso
            if progress_callback: progress_callback(100)

            msg = (f"Extração concluída com sucesso!\n\n"
                   f"CNPJ Declarante: {cnpj_declarante}\n"
                   f"Total de Chaves de ENTRADA encontradas: {len(keys_found)}\n"
                   f"Arquivo salvo em: {output_p.name}")
            
            logger.info(f"Extração finalizada. {len(keys_found)} chaves salvas.")
            return True, msg

        except Exception as e:
            logger.error(f"Erro na extração de chaves: {e}", exc_info=True)
            return False, f"Erro durante a extração: {str(e)}"