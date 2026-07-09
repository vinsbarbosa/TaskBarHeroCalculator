import os
import shutil
import re
import random
from PIL import ImageGrab, Image, ImageOps

# Tenta configurar o caminho do Tesseract
TESSERACT_AVAILABLE = False

try:
    import pytesseract
    # Candidatos comuns de instalação no Windows
    tesseract_paths = [
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        os.path.expandvars(r"%LOCALAPPDATA%\Tesseract-OCR\tesseract.exe"),
    ]
    
    # Verifica se já está no PATH
    if shutil.which("tesseract"):
        TESSERACT_AVAILABLE = True
    else:
        # Tenta caminhos alternativos
        for path in tesseract_paths:
            if os.path.exists(path):
                pytesseract.pytesseract.tesseract_cmd = path
                TESSERACT_AVAILABLE = True
                break
except ImportError:
    pass

# Estado interno da simulação para quando o OCR não estiver disponível
_sim_values = {"exp": 171403576, "gold": 50000}

def read_numeric_region(coords, val_type="exp"):
    """
    Captura a região da tela delimitada por coords (x1, y1, x2, y2)
    e tenta extrair o valor numérico via OCR.
    
    Se o Tesseract não estiver disponível, gera valores fictícios incrementais
    para permitir teste e simulação do programa.
    """
    if coords is None:
        return None
        
    global TESSERACT_AVAILABLE, _sim_values
    
    if not TESSERACT_AVAILABLE:
        # Modo de Simulação: Incrementa levemente para dar dinamismo ao teste
        if val_type == "exp":
            _sim_values["exp"] += random.randint(1000, 5000)
            return _sim_values["exp"]
        else:
            _sim_values["gold"] += random.randint(50, 200)
            return _sim_values["gold"]
            
    try:
        # Captura a tela
        img = ImageGrab.grab(bbox=coords)
        
        # Pré-processamento de imagem para melhorar o OCR de números
        # Converte para tons de cinza
        img_gray = img.convert("L")
        # Aumenta o tamanho da imagem para facilitar a leitura de fontes pequenas
        img_resized = img_gray.resize((img_gray.width * 2, img_gray.height * 2), Image.Resampling.LANCZOS)
        # Binarização (Threshold)
        img_bin = img_resized.point(lambda x: 0 if x < 128 else 255, '1')
        
        # Configuração para buscar apenas dígitos
        config_digits = r'--psm 6 -c tessedit_char_whitelist=0123456789.,'
        text = pytesseract.image_to_string(img_bin, config=config_digits)
        
        # Remove caracteres indesejados e extrai números
        clean_text = re.sub(r'[^\d]', '', text.strip())
        
        if clean_text:
            return int(clean_text)
            
        # Tenta novamente na imagem em tons de cinza direta se a binarização falhou
        text_fallback = pytesseract.image_to_string(img_resized, config=config_digits)
        clean_text_fb = re.sub(r'[^\d]', '', text_fallback.strip())
        if clean_text_fb:
            return int(clean_text_fb)
            
        return None
        
    except Exception as e:
        # Em caso de falha no OCR de imagem ou pytesseract, retorna simulado
        print(f"[OCR Error] {e}. Usando simulação.")
        if val_type == "exp":
            _sim_values["exp"] += random.randint(1000, 5000)
            return _sim_values["exp"]
        else:
            _sim_values["gold"] += random.randint(50, 200)
            return _sim_values["gold"]

def check_tesseract():
    """Retorna True se o OCR do Tesseract estiver disponível no sistema."""
    return TESSERACT_AVAILABLE
