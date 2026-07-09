from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter
import os
import re

def export_to_excel(logs, filepath="historico_calculadora.xlsx", force_session_id=None):
    """
    Exporta a lista de logs coletada para o arquivo do Excel.
    - Se o arquivo já existir, abre-o e adiciona uma nova sessão.
    - Se force_session_id for passado, utiliza-o como ID de sessão, caso contrário autoincrementa.
    """
    file_exists = os.path.exists(filepath)
    
    if file_exists:
        try:
            wb = load_workbook(filepath)
            ws = wb.active
        except Exception:
            wb = Workbook()
            ws = wb.active
            ws.title = "Histórico de Progresso"
            file_exists = False
    else:
        wb = Workbook()
        ws = wb.active
        ws.title = "Histórico de Progresso"
    
    # Ativa linhas de grade
    ws.views.sheetView[0].showGridLines = True
    
    # Cabeçalhos
    headers = [
        "ID",
        "Data/Hora",
        "Tempo Decorrido",
        "Valor EXP",
        "Diferença EXP",
        "EXP/h",
        "Valor Gold",
        "Diferença Gold",
        "Gold/h",
        "Nível",
        "Fase",
        "Ato",
        "Composição Ativa"
    ]
    
    header_font = Font(name="Segoe UI", size=11, bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="2A4D69", end_color="2A4D69", fill_type="solid")
    align_center = Alignment(horizontal="center", vertical="center")
    align_left = Alignment(horizontal="left", vertical="center")
    
    # Se for um arquivo novo ou vazio, escreve cabeçalhos
    if not file_exists or ws.max_row < 1 or ws.cell(row=1, column=1).value != "ID":
        ws.delete_rows(1, ws.max_row + 1)  # Garante limpeza
        for col_idx, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col_idx, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = align_center
        last_session_id = 0
    else:
        # Encontra o último ID numérico no arquivo para poder incrementar
        last_session_id = 0
        for r in range(2, ws.max_row + 1):
            cell_val = str(ws.cell(row=r, column=1).value or "")
            match = re.search(r'ID:(\d+)', cell_val)
            if match:
                last_session_id = max(last_session_id, int(match.group(1)))
                
    # ID da nova sessão
    if force_session_id is not None:
        curr_session_str = force_session_id
    else:
        curr_session_str = f"ID:{last_session_id + 1:04d}"
    
    # Define a linha de início para append
    start_row = ws.max_row + 1
    start_exp = None
    start_gold = None
    
    for idx, log in enumerate(logs):
        row_idx = start_row + idx
        
        try:
            curr_exp = int(log.get("exp", 0)) if log.get("exp") else 0
        except ValueError:
            curr_exp = 0
            
        try:
            curr_gold = int(log.get("gold", 0)) if log.get("gold") else 0
        except ValueError:
            curr_gold = 0
            
        if start_exp is None and curr_exp > 0:
            start_exp = curr_exp
        if start_gold is None and curr_gold > 0:
            start_gold = curr_gold
            
        diff_exp = curr_exp - start_exp if (start_exp is not None) else 0
        diff_gold = curr_gold - start_gold if (start_gold is not None) else 0
        
        ws.cell(row=row_idx, column=1, value=curr_session_str).alignment = align_center
        ws.cell(row=row_idx, column=2, value=log.get("timestamp", "")).alignment = align_center
        ws.cell(row=row_idx, column=3, value=log.get("tempo_decorrido", "")).alignment = align_center
        ws.cell(row=row_idx, column=4, value=curr_exp).alignment = align_left
        ws.cell(row=row_idx, column=5, value=diff_exp).alignment = align_left
        ws.cell(row=row_idx, column=6, value=log.get("exp_ph", 0)).alignment = align_left
        ws.cell(row=row_idx, column=7, value=curr_gold).alignment = align_left
        ws.cell(row=row_idx, column=8, value=diff_gold).alignment = align_left
        ws.cell(row=row_idx, column=9, value=log.get("gold_ph", 0)).alignment = align_left
        ws.cell(row=row_idx, column=10, value=log.get("nivel", "")).alignment = align_center
        ws.cell(row=row_idx, column=11, value=log.get("fase", "")).alignment = align_center
        ws.cell(row=row_idx, column=12, value=log.get("ato", "")).alignment = align_center
        ws.cell(row=row_idx, column=13, value=log.get("composicao", "")).alignment = align_left

    # Auto-ajuste de largura de colunas
    for col in ws.columns:
        max_len = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            val_str = str(cell.value or '')
            if len(val_str) > max_len:
                max_len = len(val_str)
        ws.column_dimensions[col_letter].width = max(max_len + 4, 12)
        
    wb.save(filepath)
    return os.path.abspath(filepath)
