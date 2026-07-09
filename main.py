import sys
import os
import ctypes

# Configura DPI awareness para evitar problemas de captura de tela em monitores com escala ativa (High DPI)
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2) # PROCESS_PER_MONITOR_DPI_AWARE
except Exception:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass

# Adiciona o diretório atual ao path para garantir importações corretas de core e ui
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from ui.main_window import MainWindow

def main():
    print("Iniciando a Calculadora THB...")
    app = MainWindow()
    app.run()

if __name__ == "__main__":
    main()
