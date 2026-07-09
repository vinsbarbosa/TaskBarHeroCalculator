import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import webbrowser
from PIL import Image, ImageTk
from ui.region_selector import select_screen_region
from core.tracker import ProgressTracker
from core.excel_exporter import export_to_excel
from core.ocr_processor import check_tesseract, read_numeric_region

class ToolTip:
    """Helper class to show dynamic localized hover tooltips in Tkinter."""
    def __init__(self, widget, get_text_func):
        self.widget = widget
        self.get_text_func = get_text_func
        self.tipwindow = None
        self.id = None
        self.x = self.y = 0
        self.widget.bind("<Enter>", self.enter)
        self.widget.bind("<Leave>", self.leave)
         
    def enter(self, event=None):
        self.schedule()
         
    def leave(self, event=None):
        self.unschedule()
        self.hide_tip()
         
    def schedule(self):
        self.unschedule()
        self.id = self.widget.after(500, self.show_tip)
         
    def unschedule(self):
        id_ = self.id
        self.id = None
        if id_:
            self.widget.after_cancel(id_)
             
    def show_tip(self, event=None):
        x, y, cx, cy = self.widget.bbox("insert")
        x = x + self.widget.winfo_rootx() + 20
        y = y + cx + self.widget.winfo_rooty() + 20
        self.tipwindow = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f"+{x}+{y}")
        lbl = tk.Label(
            tw, text=self.get_text_func(), justify="left",
            background="#2E3245", foreground="#D2D6DC", relief="solid", bd=1,
            font=("Helvetica", 8, "normal"), padx=5, pady=3
        )
        lbl.pack(ipadx=1)
        tw.attributes("-topmost", True)
         
    def hide_tip(self):
        tw = self.tipwindow
        self.tipwindow = None
        if tw:
            tw.destroy()

class MainWindow:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("THB - Calculadora de Progresso")
        
        # Define a janela como sem bordas (custom skin)
        self.root.overrideredirect(True)
        
        # Escala padrão da interface (0.5 = compacto por padrão, 1.0 = normal)
        self.ui_scale = 0.5
        
        # Coores do Tema RPG
        self.panel_bg = "#1B1D28"          
        self.accent_gold = "#CFA853"       
        self.accent_gold_hover = "#E5C170" 
        self.accent_red = "#FF4646"        
        self.text_color = "#E2E4EB"        
        self.border_color = "#2E3245"      
        
        self.exp_coords = None
        self.gold_coords = None
        
        self.chars = {
            "Knight": tk.BooleanVar(value=False),
            "Sorcerer": tk.BooleanVar(value=False),
            "Ranger": tk.BooleanVar(value=False),
            "Hunter": tk.BooleanVar(value=False),
            "Slayer": tk.BooleanVar(value=False)
        }
        
        self.tracker = ProgressTracker(
            log_callback=self.add_log_line,
            status_callback=self.update_status,
            stop_callback=self.on_tracker_stop
        )
        
        # Opacidade e Sempre no Topo (Always on Top)
        self.opacity = tk.DoubleVar(value=1.0)
        self.always_on_top = tk.BooleanVar(value=False)
        
        # Diretório de salvamento dos logs (Padrão: raiz do projeto)
        self.save_dir = tk.StringVar(value=os.path.abspath("."))
        
        # Tradução e Idioma Atual (Pt-br, Inglês, Espanhol, Japonês, Russo)
        self.lang = tk.StringVar(value="Pt-br")
        self.translations = {
            "Pt-br": {
                "nivel": "Nível:",
                "fase": "Fase:",
                "ato": "Ato:",
                "duracao": "Duração da Run:",
                "reset": "Resetar 🔄",
                "download": "DOWNLOAD EXCEL",
                "open_folder": "Abrir Pasta 📂",
                "exp_gained": "EXP Ganha: +{}",
                "gold_gained": "Gold Ganho: +{}",
                "exp_g_zero": "EXP Ganha: 0",
                "gold_g_zero": "Gold Ganho: 0",
                "exp_ph": "EXP/h: +{}",
                "gold_ph": "Gold/h: +{}",
                "exp_ph_zero": "EXP/h: 0",
                "gold_ph_zero": "Gold/h: 0",
                "status_stopped": "Status: Parado",
                "status_active": "Ativo - Tempo Decorrido: ",
                "ocr_verifying": "OCR: Verificando...",
                "ocr_active": "OCR: Tesseract Ativo ✅",
                "ocr_simulated": "OCR: Simulação Ativa (Instale o Tesseract)",
                "exp_not_selected": "Região EXP: Não Selecionada ❌",
                "gold_not_selected": "Região Gold: Não Selecionada ❌",
                "exp_calibrated": "Região EXP: Calibrada ✅ ({})",
                "gold_calibrated": "Região Gold: Calibrada ✅ ({})",
                "exp_fail": "Região EXP: Falha ao ler valor ❌",
                "gold_fail": "Região Gold: Falha ao ler valor ❌",
                "status_title": "Status: ",
                "help_title": "📖 GUIA DE AJUDA & INFORMAÇÕES",
                "help_version": "Versão do Aplicativo: v1.0.0",
                "help_youtube": "Vídeos / Tutoriais do YouTube: (Breve link disponível)",
                "help_credits": "feito por Misteremio",
                "tt_calc_exp": "Calibrar / Selecionar região de EXP na tela",
                "tt_calc_gold": "Calibrar / Selecionar região de Gold na tela",
                "tt_start": "Iniciar o monitoramento da tela",
                "tt_stop": "Parar e salvar os dados no Excel",
                "tt_save_csv": "Salvar no Histórico Geral do Excel",
                "tt_help": "Ajuda e Guia de Utilização",
                "tt_settings": "Configurar escala, opacidade e topo",
                "tt_dash": "Visualizar Dashboard e Histórico de Runs",
                "tt_lang": "Alterar idioma do aplicativo",
                "btn_calib_exp": "CALIBRAR EXP ⚔",
                "btn_calib_gold": "CALIBRAR GOLD 💰",
                "btn_start_txt": "INICIAR ▶",
                "btn_stop_txt": "PARAR ⏸"
            },
            "Inglês": {
                "nivel": "Level:",
                "fase": "Phase:",
                "ato": "Act:",
                "duracao": "Run Duration:",
                "reset": "Reset 🔄",
                "download": "DOWNLOAD EXCEL",
                "open_folder": "Open Folder 📂",
                "exp_gained": "EXP Gained: +{}",
                "gold_gained": "Gold Gained: +{}",
                "exp_g_zero": "EXP Gained: 0",
                "gold_g_zero": "Gold Gained: 0",
                "exp_ph": "EXP/h: +{}",
                "gold_ph": "Gold/h: +{}",
                "exp_ph_zero": "EXP/h: 0",
                "gold_ph_zero": "Gold/h: 0",
                "status_stopped": "Status: Stopped",
                "status_active": "Active - Elapsed Time: ",
                "ocr_verifying": "OCR: Verifying...",
                "ocr_active": "OCR: Tesseract Active ✅",
                "ocr_simulated": "OCR: Simulation Mode Active (Install Tesseract)",
                "exp_not_selected": "EXP Region: Not Selected ❌",
                "gold_not_selected": "Gold Region: Not Selected ❌",
                "exp_calibrated": "EXP Region: Calibrated ✅ ({})",
                "gold_calibrated": "Gold Region: Calibrated ✅ ({})",
                "exp_fail": "EXP Region: Failed to read value ❌",
                "gold_fail": "Gold Region: Failed to read value ❌",
                "status_title": "Status: ",
                "help_title": "📖 HELP GUIDE & INFORMATION",
                "help_version": "Application Version: v1.0.0",
                "help_youtube": "YouTube Videos / Tutorials: (Link coming soon)",
                "help_credits": "made by Misteremio",
                "tt_calc_exp": "Calibrate / Select EXP region on screen",
                "tt_calc_gold": "Calibrate / Select Gold region on screen",
                "tt_start": "Start screen monitoring",
                "tt_stop": "Stop and save data to Excel",
                "tt_save_csv": "Save to Excel General History",
                "tt_help": "Help and User Guide",
                "tt_settings": "Configure scale, opacity and topmost",
                "tt_dash": "View Dashboard and Run History",
                "tt_lang": "Change application language",
                "btn_calib_exp": "CALIBRATE EXP ⚔",
                "btn_calib_gold": "CALIBRATE GOLD 💰",
                "btn_start_txt": "START ▶",
                "btn_stop_txt": "STOP ⏸"
            },
            "Espanhol": {
                "nivel": "Nivel:",
                "fase": "Fase:",
                "ato": "Acto:",
                "duracao": "Duración de Run:",
                "reset": "Reiniciar 🔄",
                "download": "DESCARGAR EXCEL",
                "open_folder": "Abrir Carpeta 📂",
                "exp_gained": "EXP Ganada: +{}",
                "gold_gained": "Oro Ganado: +{}",
                "exp_g_zero": "EXP Ganada: 0",
                "gold_g_zero": "Oro Ganado: 0",
                "exp_ph": "EXP/h: +{}",
                "gold_ph": "Oro/h: +{}",
                "exp_ph_zero": "EXP/h: 0",
                "gold_ph_zero": "Oro/h: 0",
                "status_stopped": "Estado: Detenido",
                "status_active": "Activo - Tiempo Transcurrido: ",
                "ocr_verifying": "OCR: Verificando...",
                "ocr_active": "OCR: Tesseract Activo ✅",
                "ocr_simulated": "OCR: Modo Simulación Activo (Instalar Tesseract)",
                "exp_not_selected": "Región EXP: No Seleccionada ❌",
                "gold_not_selected": "Región Oro: No Seleccionada ❌",
                "exp_calibrated": "Región EXP: Calibrada ✅ ({})",
                "gold_calibrated": "Región Oro: Calibrada ✅ ({})",
                "exp_fail": "Región EXP: Error al leer valor ❌",
                "gold_fail": "Región Oro: Error al leer valor ❌",
                "status_title": "Estado: ",
                "help_title": "📖 GUÍA DE AYUDA E INFORMACIÓN",
                "help_version": "Versión de la Aplicación: v1.0.0",
                "help_youtube": "Videos / Tutoriales de YouTube: (Pronto enlace disponible)",
                "help_credits": "hecho por Misteremio",
                "tt_calc_exp": "Calibrar / Seleccionar región de EXP en la pantalla",
                "tt_calc_gold": "Calibrar / Seleccionar región de Oro en la pantalla",
                "tt_start": "Iniciar el seguimiento de la pantalla",
                "tt_stop": "Detener el seguimiento y guardar en Excel",
                "tt_save_csv": "Guardar en el Historial General de Excel",
                "tt_help": "Ayuda y Guía de Usuario",
                "tt_settings": "Configurar escala, opacidad y siempre visible",
                "tt_dash": "Ver el Dashboard y el Historial",
                "tt_lang": "Cambiar idioma de la aplicación",
                "btn_calib_exp": "CALIBRAR EXP ⚔",
                "btn_calib_gold": "CALIBRAR ORO 💰",
                "btn_start_txt": "INICIAR ▶",
                "btn_stop_txt": "DETENER ⏸"
            },
            "Japonês": {
                "nivel": "レベル:",
                "fase": "フェーズ:",
                "ato": "アクト:",
                "duracao": "ラン時間:",
                "reset": "リセット 🔄",
                "download": "EXCELダウンロード",
                "open_folder": "フォルダを開く 📂",
                "exp_gained": "獲得EXP: +{}",
                "gold_gained": "獲得ゴールド: +{}",
                "exp_g_zero": "獲得EXP: 0",
                "gold_g_zero": "獲得ゴールド: 0",
                "exp_ph": "EXP/h: +{}",
                "gold_ph": "ゴールド/h: +{}",
                "exp_ph_zero": "EXP/h: 0",
                "gold_ph_zero": "ゴールド/h: 0",
                "status_stopped": "ステータス: 停止中",
                "status_active": "アクティブ - 経過時間: ",
                "ocr_verifying": "OCR: 検証中...",
                "ocr_active": "OCR: Tesseract有効 ✅",
                "ocr_simulated": "OCR: シミュレーションモード有効 (Tesseractをインストールしてください)",
                "exp_not_selected": "EXP領域: 未選択 ❌",
                "gold_not_selected": "ゴールド領域: 未選択 ❌",
                "exp_calibrated": "EXP領域: キャリブレーション完了 ✅ ({})",
                "gold_calibrated": "ゴールド領域: キャリブレーション完了 ✅ ({})",
                "exp_fail": "EXP領域: 値の読み取り失敗 ❌",
                "gold_fail": "ゴールド領域: 値의 読み取り失敗 ❌",
                "status_title": "ステータс: ",
                "help_title": "📖 ヘルプガイド＆情報",
                "help_version": "アプリバージョン: v1.0.0",
                "help_youtube": "YouTube動画/チュートリアル: (近日公開予定)",
                "help_credits": "Misteremioによる制作",
                "tt_calc_exp": "画面上のEXP領域を調整/選択します",
                "tt_calc_gold": "画面上のゴールド領域を調整/選択します",
                "tt_start": "画面トラッキングを開始します",
                "tt_stop": "トラッキングを停止してExcelに保存します",
                "tt_save_csv": "Excel総合履歴に保存します",
                "tt_help": "ヘルプとユーザーガイド",
                "tt_settings": "スケール、不透明度、最前面を設定します",
                "tt_dash": "ダッシュボードとランの履歴を表示します",
                "tt_lang": "アプリの言語を変更します",
                "btn_calib_exp": "EXP 調整 ⚔",
                "btn_calib_gold": "ゴールド 調整 💰",
                "btn_start_txt": "開始 ▶",
                "btn_stop_txt": "停止 ⏸"
            },
            "Russo": {
                "nivel": "Уровень:",
                "fase": "Фаза:",
                "ato": "Акт:",
                "duracao": "Длительность:",
                "reset": "Сбросить 🔄",
                "download": "СКАЧАТЬ EXCEL",
                "open_folder": "Открыть Папку 📂",
                "exp_gained": "Опыт: +{}",
                "gold_gained": "Золото: +{}",
                "exp_g_zero": "Опыт: 0",
                "gold_g_zero": "Золото: 0",
                "exp_ph": "Опыт/ч: +{}",
                "gold_ph": "Золото/ч: +{}",
                "exp_ph_zero": "Опыт/ч: 0",
                "gold_ph_zero": "Золото/ч: 0",
                "status_stopped": "Статус: Остановлено",
                "status_active": "Активно - Прошло времени: ",
                "ocr_verifying": "OCR: Проверка...",
                "ocr_active": "OCR: Tesseract Активен ✅",
                "ocr_simulated": "OCR: Активен Режим Симуляции (Установите Tesseract)",
                "exp_not_selected": "Регион Опыта: Не выбран ❌",
                "gold_not_selected": "Регион Золота: Не выбран ❌",
                "exp_calibrated": "Регион Опыта: Откалиброван ✅ ({})",
                "gold_calibrated": "Регион Золота: Откалиброван ✅ ({})",
                "exp_fail": "Регион Опыта: Ошибка чтения значения ❌",
                "gold_fail": "Регион Золота: Ошибка чтения значения ❌",
                "status_title": "Статус: ",
                "help_title": "📖 РУКОВОДСТВО И ИНФОРМАЦИЯ",
                "help_version": "Версия приложения: v1.0.0",
                "help_youtube": "Видео / Уроки на YouTube: (Ссылка скоро появится)",
                "help_credits": "создано Misteremio",
                "tt_calc_exp": "Откалибровать / Выбрать область EXP на экране",
                "tt_calc_gold": "Откалибровать / Выбрать область Gold на экране",
                "tt_start": "Начать мониторинг экрана",
                "tt_stop": "Остановить и сохранить в Excel",
                "tt_save_csv": "Сохранить в Общую Историю Excel",
                "tt_help": "Справка и руководство пользователя",
                "tt_settings": "Настройка масштаба, прозрачности и поверх остальных",
                "tt_lang": "Изменить язык приложения",
                "btn_calib_exp": "КАЛИБРОВКА EXP ⚔",
                "btn_calib_gold": "КАЛИБРОВКА GOLD 💰",
                "btn_start_txt": "СТАРТ ▶",
                "btn_stop_txt": "СТОП ⏸"
            }
        }
        
        # Imagem 1x1 para dimensionar botões de texto em pixels
        self.pixel_img = tk.PhotoImage(width=1, height=1)
        
        # Bind do evento Map para reativar overrideredirect ao restaurar janela
        self.root.bind("<Map>", self.on_window_map)
        
        # Inicializa o root ocultado para que a janela principal não pisque antes de escolher o idioma
        self.root.withdraw()
        self.load_images()
        self.show_language_selector_startup()

    def center_window(self):
        self.root.update_idletasks()
        width = int(1024 * self.ui_scale)
        height = int(795 * self.ui_scale)
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")

    def get_font(self, family, size, weight=""):
        """Retorna uma tupla de fonte escalada com tamanho mínimo legível."""
        scaled_size = max(int(size * self.ui_scale), 6)
        if weight:
            return (family, scaled_size, weight)
        return (family, scaled_size)

    def load_images(self):
        """Carrega e redimensiona os assets com base na escala atual (self.ui_scale)."""
        self.images = {}
        img_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "appimg")
        scale = self.ui_scale
        
        # Definição dos tamanhos normais
        assets = {
            "bg_main_window.png": (1024, 795),
            "btn_calc_exp.png": (221, 62),
            "btn_calc_gold.png": (221, 62),
            "btn_start.png": (120, 34),
            "btn_stop.png": (120, 34),
            "btn_save_csv.png": (60, 60),
            "icon_close.png": (32, 32),
            "icon_minimize.png": (32, 32),
            "selector_active.png": (22, 22),
            "selector_inactive.png": (22, 22)
        }
        
        for name, size in assets.items():
            path = os.path.join(img_dir, name)
            # Multiplica o tamanho original pela escala atual
            scaled_size = (int(size[0] * scale), int(size[1] * scale))
            if os.path.exists(path):
                img = Image.open(path).resize(scaled_size, Image.Resampling.LANCZOS)
                self.images[name] = ImageTk.PhotoImage(img)
            else:
                img = Image.new("RGBA", scaled_size, (30, 30, 40, 255))
                self.images[name] = ImageTk.PhotoImage(img)
                print(f"[Aviso] Asset nao encontrado: {path}")

    def setup_ui(self):
        scale = self.ui_scale
        w, h = int(1024 * scale), int(795 * scale)
        self.root.geometry(f"{w}x{h}")
        
        # Aplica configurações de opacidade e topo
        self.root.attributes("-alpha", self.opacity.get())
        self.root.attributes("-topmost", self.always_on_top.get())
        
        # Guarda valores anteriores para restaurar se já existiam
        nivel_val = self.cb_nivel.get() if hasattr(self, "cb_nivel") else "Normal"
        fase_val = self.cb_fase.get() if hasattr(self, "cb_fase") else "Fase 2"
        ato_val = self.cb_ato.get() if hasattr(self, "cb_ato") else "Ato 1"
        duration_val = self.cb_duration.get() if hasattr(self, "cb_duration") else "Endless"
        
        # Canvas de Fundo
        self.bg_canvas = tk.Canvas(self.root, width=w, height=h, highlightthickness=0)
        self.bg_canvas.pack(fill="both", expand=True)
        self.bg_canvas.create_image(0, 0, image=self.images["bg_main_window.png"], anchor="nw")
        
        # Arrastar janela borderless pelo topo
        self.bg_canvas.bind("<ButtonPress-1>", self.start_drag)
        self.bg_canvas.bind("<B1-Motion>", self.drag_window)
        
        # --- BOTÕES DE CONTROLE DA JANELA (Fechar / Minimizar / Configurações / Dashboard) ---
        btn_close = tk.Button(
            self.root, image=self.images["icon_close.png"], bg="#1A1B24", activebackground="#2A2C3A",
            bd=0, relief="flat", cursor="hand2", command=self.root.destroy,
            width=int(32 * scale), height=int(32 * scale)
        )
        self.bg_canvas.create_window(int(955 * scale), int(30 * scale), window=btn_close, anchor="center")
        
        btn_min = tk.Button(
            self.root, image=self.images["icon_minimize.png"], bg="#1A1B24", activebackground="#2A2C3A",
            bd=0, relief="flat", cursor="hand2", command=self.minimize_window,
            width=int(32 * scale), height=int(32 * scale)
        )
        self.bg_canvas.create_window(int(915 * scale), int(30 * scale), window=btn_min, anchor="center")
        
        # Botão de Configurações (Engrenagem unicode)
        btn_settings = tk.Button(
            self.root, text="⚙", font=self.get_font("Georgia", 14, "bold"), fg=self.accent_gold,
            bg="#1A1B24", activebackground="#2A2C3A", bd=0, relief="flat", cursor="hand2",
            command=self.open_settings, image=self.pixel_img, compound="center",
            width=int(32 * scale), height=int(32 * scale)
        )
        self.bg_canvas.create_window(int(875 * scale), int(30 * scale), window=btn_settings, anchor="center")

        # Botão de Dashboard / Overview (Gráfico unicode)
        btn_dash = tk.Button(
            self.root, text="📊", font=self.get_font("Georgia", 14, "bold"), fg=self.accent_gold,
            bg="#1A1B24", activebackground="#2A2C3A", bd=0, relief="flat", cursor="hand2",
            command=self.open_dashboard, image=self.pixel_img, compound="center",
            width=int(32 * scale), height=int(32 * scale)
        )
        self.bg_canvas.create_window(int(835 * scale), int(30 * scale), window=btn_dash, anchor="center")
        
        # Botão de Ajuda ? (Interrogação unicode)
        btn_help = tk.Button(
            self.root, text="?", font=self.get_font("Georgia", 14, "bold"), fg=self.accent_gold,
            bg="#1A1B24", activebackground="#2A2C3A", bd=0, relief="flat", cursor="hand2",
            command=self.open_help, image=self.pixel_img, compound="center",
            width=int(32 * scale), height=int(32 * scale)
        )
        self.bg_canvas.create_window(int(795 * scale), int(30 * scale), window=btn_help, anchor="center")
        
        # Botão de Idioma / Tradução (Globo unicode)
        btn_lang = tk.Button(
            self.root, text="🌐", font=self.get_font("Georgia", 14, "bold"), fg=self.accent_gold,
            bg="#1A1B24", activebackground="#2A2C3A", bd=0, relief="flat", cursor="hand2",
            command=self.open_language_selector, image=self.pixel_img, compound="center",
            width=int(32 * scale), height=int(32 * scale)
        )
        self.bg_canvas.create_window(int(755 * scale), int(30 * scale), window=btn_lang, anchor="center")
        
        # Associa Tooltips aos Botões do Cabeçalho
        ToolTip(btn_settings, lambda: self.translations[self.lang.get()]["tt_settings"])
        ToolTip(btn_dash, lambda: self.translations[self.lang.get()]["tt_dash"])
        ToolTip(btn_help, lambda: self.translations[self.lang.get()]["tt_help"])
        ToolTip(btn_lang, lambda: self.translations[self.lang.get()]["tt_lang"])
        ToolTip(btn_close, lambda: "Close" if self.lang.get() == "Inglês" else "Fechar")
        ToolTip(btn_min, lambda: "Minimize" if self.lang.get() == "Inglês" else "Minimizar")

        # --- PÁGINA ESQUERDA ---
        
        # Botão Calibrar região EXP
        self.btn_exp = tk.Button(
            self.root, image=self.images["btn_calc_exp.png"], bg="#191B24", activebackground="#252733",
            bd=0, relief="flat", cursor="hand2", command=self.select_exp_region
        )
        self.bg_canvas.create_window(int(260 * scale), int(140 * scale), window=self.btn_exp, anchor="center")
        ToolTip(self.btn_exp, lambda: self.translations[self.lang.get()]["tt_calc_exp"])
        
        # Rótulo Status EXP
        self.lbl_calib_exp = tk.Label(
            self.root, text="EXP: INCOMPLETE ❌", font=self.get_font("Helvetica", 8, "bold"),
            fg="#FF5555", bg="#201A15"
        )
        self.bg_canvas.create_window(int(260 * scale), int(180 * scale), window=self.lbl_calib_exp, anchor="center")
        
        # Caixa de LOG
        log_frame = tk.Frame(self.root, bg="#0E0F14", bd=1, relief="solid")
        self.log_text = tk.Text(
            log_frame, width=max(int(47 * scale), 20), height=max(int(12 * scale), 6),
            bg="#0E0F14", fg="#A8B2C1", font=self.get_font("Consolas", 8), wrap="word", bd=0, insertbackground="white"
        )
        self.log_text.pack(side="left", fill="both", expand=True)
        
        scrollbar = tk.Scrollbar(log_frame, command=self.log_text.yview, bg="#0E0F14")
        scrollbar.pack(side="right", fill="y")
        self.log_text.config(yscrollcommand=scrollbar.set)
        
        self.bg_canvas.create_window(
            int(260 * scale), int(315 * scale), window=log_frame, anchor="center",
            width=int(340 * scale), height=int(200 * scale)
        )
        
        # Comboboxes Nível, Fase, Ato
        config_frame = tk.Frame(self.root, bg="#1B1D28")
        
        tk.Label(config_frame, text="Nível:", font=self.get_font("Helvetica", 8, "bold"), fg=self.text_color, bg="#1B1D28").grid(row=0, column=0, padx=2)
        self.cb_nivel = ttk.Combobox(config_frame, values=["Normal", "Pesadelo", "Inferno", "Tormento"], width=max(int(8 * scale), 6), state="readonly", font=self.get_font("Helvetica", 8))
        self.cb_nivel.set(nivel_val)
        self.cb_nivel.grid(row=0, column=1, padx=3)
        
        tk.Label(config_frame, text="Fase:", font=self.get_font("Helvetica", 8, "bold"), fg=self.text_color, bg="#1B1D28").grid(row=0, column=2, padx=2)
        self.cb_fase = ttk.Combobox(config_frame, values=[f"Fase {i}" for i in range(1, 11)], width=max(int(6 * scale), 4), state="readonly", font=self.get_font("Helvetica", 8))
        self.cb_fase.set(fase_val)
        self.cb_fase.grid(row=0, column=3, padx=3)
        
        tk.Label(config_frame, text="Ato:", font=self.get_font("Helvetica", 8, "bold"), fg=self.text_color, bg="#1B1D28").grid(row=0, column=4, padx=2)
        self.cb_ato = ttk.Combobox(config_frame, values=["Ato 1", "Ato 2", "Ato 3"], width=max(int(6 * scale), 4), state="readonly", font=self.get_font("Helvetica", 8))
        self.cb_ato.set(ato_val)
        self.cb_ato.grid(row=0, column=5, padx=3)
        
        # Comboboxes Nível, Fase, Ato
        config_frame = tk.Frame(self.root, bg="#1B1D28")
        
        self.lbl_nivel_title = tk.Label(config_frame, text="Nível:", font=self.get_font("Helvetica", 8, "bold"), fg=self.text_color, bg="#1B1D28")
        self.lbl_nivel_title.grid(row=0, column=0, padx=2)
        self.cb_nivel = ttk.Combobox(config_frame, values=["Normal", "Pesadelo", "Inferno", "Tormento"], width=max(int(8 * scale), 6), state="readonly", font=self.get_font("Helvetica", 8))
        self.cb_nivel.set(nivel_val)
        self.cb_nivel.grid(row=0, column=1, padx=3)
        
        self.lbl_fase_title = tk.Label(config_frame, text="Fase:", font=self.get_font("Helvetica", 8, "bold"), fg=self.text_color, bg="#1B1D28")
        self.lbl_fase_title.grid(row=0, column=2, padx=2)
        self.cb_fase = ttk.Combobox(config_frame, values=[f"Fase {i}" for i in range(1, 11)], width=max(int(6 * scale), 4), state="readonly", font=self.get_font("Helvetica", 8))
        self.cb_fase.set(fase_val)
        self.cb_fase.grid(row=0, column=3, padx=3)
        
        self.lbl_ato_title = tk.Label(config_frame, text="Ato:", font=self.get_font("Helvetica", 8, "bold"), fg=self.text_color, bg="#1B1D28")
        self.lbl_ato_title.grid(row=0, column=4, padx=2)
        self.cb_ato = ttk.Combobox(config_frame, values=["Ato 1", "Ato 2", "Ato 3"], width=max(int(6 * scale), 4), state="readonly", font=self.get_font("Helvetica", 8))
        self.cb_ato.set(ato_val)
        self.cb_ato.grid(row=0, column=5, padx=3)
        
        self.bg_canvas.create_window(int(260 * scale), int(440 * scale), window=config_frame, anchor="center")
        
        # Checkboxes de Personagens
        char_frame = tk.Frame(self.root, bg="#1B1D28")
        
        self.char_buttons = {}
        row, col = 0, 0
        for char_name in self.chars.keys():
            item_frame = tk.Frame(char_frame, bg="#1B1D28")
            item_frame.grid(row=row, column=col, padx=int(12 * scale), pady=int(4 * scale), sticky="w")
            
            lbl_img = tk.Label(item_frame, image=self.images["selector_inactive.png"], bg="#1B1D28", cursor="hand2")
            lbl_img.pack(side="left")
            lbl_img.bind("<Button-1>", lambda e, c=char_name: self.toggle_character(c))
            
            lbl_txt = tk.Label(item_frame, text=char_name.upper(), font=self.get_font("Consolas", 8, "bold"), fg=self.text_color, bg="#1B1D28", cursor="hand2")
            lbl_txt.pack(side="left", padx=5)
            lbl_txt.bind("<Button-1>", lambda e, c=char_name: self.toggle_character(c))
            
            self.char_buttons[char_name] = lbl_img
            
            col += 1
            if col > 1:
                col = 0
                row += 1
                
        self.bg_canvas.create_window(int(260 * scale), int(520 * scale), window=char_frame, anchor="center")
        
        # Seleção de Duração da Run (Entre a seleção de comp e os botões de ação)
        dur_frame = tk.Frame(self.root, bg="#1B1D28")
        self.lbl_dur_title = tk.Label(
            dur_frame, text="Duração da Run:", font=self.get_font("Helvetica", 8, "bold"),
            fg=self.text_color, bg="#1B1D28"
        )
        self.lbl_dur_title.pack(side="left", padx=5)
        
        self.cb_duration = ttk.Combobox(
            dur_frame, values=["15 Sec", "30 Sec", "1 Min", "Endless"],
            width=max(int(16 * scale), 12), state="readonly", font=self.get_font("Helvetica", 8)
        )
        self.cb_duration.set(duration_val)
        self.cb_duration.pack(side="left", padx=5)
        
        self.bg_canvas.create_window(int(260 * scale), int(585 * scale), window=dur_frame, anchor="center")
        
        # Botões de Ação Inferiores (Iniciar / Parar / Resetar)
        action_frame = tk.Frame(self.root, bg="#1B1D28")
        
        self.btn_stop = tk.Button(
            action_frame, image=self.images["btn_stop.png"], bg="#1B1D28", activebackground="#252733",
            bd=0, relief="flat", cursor="hand2", command=self.stop_tracking, state="disabled"
        )
        self.btn_stop.pack(side="left", padx=3)
        ToolTip(self.btn_stop, lambda: self.translations[self.lang.get()]["tt_stop"])
        
        self.btn_start = tk.Button(
            action_frame, image=self.images["btn_start.png"], bg="#1B1D28", activebackground="#252733",
            bd=0, relief="flat", cursor="hand2", command=self.start_tracking
        )
        self.btn_start.pack(side="left", padx=3)
        ToolTip(self.btn_start, lambda: self.translations[self.lang.get()]["tt_start"])
        
        self.btn_reset = tk.Button(
            action_frame, text="Resetar 🔄", font=self.get_font("Helvetica", 8, "bold"),
            bg="#2E3245", fg="#D2D6DC", activebackground="#45505C", activeforeground="white",
            relief="solid", bd=1, cursor="hand2", command=self.reset_app,
            width=max(int(10 * scale), 6), height=1
        )
        self.btn_reset.pack(side="left", padx=3)
        
        self.bg_canvas.create_window(int(260 * scale), int(645 * scale), window=action_frame, anchor="center")
        
        # --- PÁGINA DIREITA ---
        
        # Botão Calibrar região Gold
        self.btn_gold = tk.Button(
            self.root, image=self.images["btn_calc_gold.png"], bg="#191B24", activebackground="#252733",
            bd=0, relief="flat", cursor="hand2", command=self.select_gold_region
        )
        self.bg_canvas.create_window(int(760 * scale), int(140 * scale), window=self.btn_gold, anchor="center")
        ToolTip(self.btn_gold, lambda: self.translations[self.lang.get()]["tt_calc_gold"])
        
        # Rótulo Status Gold
        self.lbl_calib_gold = tk.Label(
            self.root, text="GOLD: INCOMPLETE ❌", font=self.get_font("Helvetica", 8, "bold"),
            fg="#FF5555", bg="#201A15"
        )
        self.bg_canvas.create_window(int(760 * scale), int(180 * scale), window=self.lbl_calib_gold, anchor="center")
        
        # --- RÓTULOS MOVIDOS PARA CIMA DA DIV (Diretamente no Canvas da página direita) ---
        self.lbl_ocr_indicator = tk.Label(
            self.root, text="OCR: Verificando...", font=self.get_font("Helvetica", 8, "bold"),
            fg="#FFA500", bg="#1B1D28"
        )
        self.bg_canvas.create_window(int(590 * scale), int(210 * scale), window=self.lbl_ocr_indicator, anchor="w")
        
        self.lbl_exp_coords = tk.Label(
            self.root, text="Região EXP: Não Selecionada ❌", font=self.get_font("Helvetica", 8),
            fg="#A8B2C1", bg="#1B1D28"
        )
        self.bg_canvas.create_window(int(590 * scale), int(235 * scale), window=self.lbl_exp_coords, anchor="w")
        
        self.lbl_gold_coords = tk.Label(
            self.root, text="Região Gold: Não Selecionada ❌", font=self.get_font("Helvetica", 8),
            fg="#A8B2C1", bg="#1B1D28"
        )
        self.bg_canvas.create_window(int(590 * scale), int(260 * scale), window=self.lbl_gold_coords, anchor="w")
        
        self.lbl_stat_status = tk.Label(
            self.root, text="Status: Parado", font=self.get_font("Helvetica", 9, "bold"),
            fg="#A8B2C1", bg="#1B1D28"
        )
        self.bg_canvas.create_window(int(590 * scale), int(290 * scale), window=self.lbl_stat_status, anchor="w")
        
        # Painel Informativo de Estatísticas (Div Reduzido)
        info_frame = tk.Frame(self.root, bg="#111219", bd=1, relief="solid")
        
        self.lbl_stat_exp = tk.Label(
            info_frame, text="EXP Ganha: 0", font=self.get_font("Helvetica", 9),
            fg="#A8B2C1", bg="#111219"
        )
        self.lbl_stat_exp.pack(anchor="w", padx=10, pady=2)
        
        self.lbl_stat_exp_ph = tk.Label(
            info_frame, text="EXP/h: 0", font=self.get_font("Helvetica", 9),
            fg="#A8B2C1", bg="#111219"
        )
        self.lbl_stat_exp_ph.pack(anchor="w", padx=10, pady=2)
        
        self.lbl_stat_gold = tk.Label(
            info_frame, text="Gold Ganho: 0", font=self.get_font("Helvetica", 9),
            fg="#A8B2C1", bg="#111219"
        )
        self.lbl_stat_gold.pack(anchor="w", padx=10, pady=2)
        
        self.lbl_stat_gold_ph = tk.Label(
            info_frame, text="Gold/h: 0", font=self.get_font("Helvetica", 9),
            fg="#A8B2C1", bg="#111219"
        )
        self.lbl_stat_gold_ph.pack(anchor="w", padx=10, pady=2)
        
        self.bg_canvas.create_window(
            int(760 * scale), int(410 * scale), window=info_frame, anchor="center",
            width=int(340 * scale), height=int(160 * scale)
        )
        
        # Download Excel & Abrir Pasta
        excel_frame = tk.Frame(self.root, bg="#1B1D28")
        
        self.btn_excel_img = tk.Button(
            excel_frame, image=self.images["btn_save_csv.png"], bg="#1B1D28", activebackground="#252733",
            bd=0, relief="flat", cursor="hand2", command=self.export_excel
        )
        self.btn_excel_img.pack(side="left")
        ToolTip(self.btn_excel_img, lambda: self.translations[self.lang.get()]["tt_save_csv"])
        
        self.lbl_excel_txt = tk.Label(
            excel_frame, text="DOWNLOAD EXCEL", font=self.get_font("Georgia", 8, "bold"),
            fg=self.accent_gold, bg="#1B1D28", cursor="hand2"
        )
        self.lbl_excel_txt.pack(side="left", padx=5)
        self.lbl_excel_txt.bind("<Button-1>", lambda e: self.export_excel())
        
        # Botão de abrir pasta do Excel
        self.btn_open_folder = tk.Button(
            excel_frame, text="Abrir Pasta 📂", font=self.get_font("Helvetica", 8, "bold"),
            bg="#2E3245", fg="#D2D6DC", activebackground="#45505C", activeforeground="white",
            relief="solid", bd=1, cursor="hand2", command=self.open_excel_folder,
            width=11, height=1
        )
        self.btn_open_folder.pack(side="left", padx=10)
        
        self.bg_canvas.create_window(int(760 * scale), int(645 * scale), window=excel_frame, anchor="center")
        
        # Aplica a tradução dos textos na UI
        self.update_ui_translations()
        
        # Atualiza os seletores visuais de personagens
        for char_name in self.chars:
            self.draw_char_indicator(char_name)

    def change_scale(self, new_scale):
        if self.ui_scale == new_scale:
            return
            
        self.ui_scale = new_scale
        
        # Salva dados do Log para não perder ao recriar a janela
        old_logs = self.log_text.get("1.0", tk.END).strip()
        
        # Destrói o canvas e filhos
        if hasattr(self, "bg_canvas"):
            self.bg_canvas.destroy()
            
        # Recarrega imagens na nova escala e reconstrói UI
        self.load_images()
        self.setup_ui()
        
        # Restaura logs e status
        self.log_text.delete("1.0", tk.END)
        self.log_text.insert(tk.END, old_logs)
        self.log_text.see(tk.END)
        
        self.check_ocr_status()
        self.update_live_stats()
        
        # Atualiza os labels das calibrações caso já estivessem salvas
        if self.exp_coords:
            val = read_numeric_region(self.exp_coords, "exp")
            val_str = f"{val:,}".replace(",", ".") if val is not None else "OK"
            self.lbl_calib_exp.config(text=f"EXP: {val_str} ✅", fg="#55FF55")
            self.lbl_exp_coords.config(text=f"Região EXP: Calibrada ✅ ({val_str})", fg="#55FF55")
            
        if self.gold_coords:
            val = read_numeric_region(self.gold_coords, "gold")
            val_str = f"{val:,}".replace(",", ".") if val is not None else "OK"
            self.lbl_calib_gold.config(text=f"GOLD: {val_str} ✅", fg="#55FF55")
            self.lbl_gold_coords.config(text=f"Região Gold: Calibrada ✅ ({val_str})", fg="#55FF55")

    def open_settings(self):
        """Abre uma janela flutuante clássica para ajustar as configurações e escala."""
        settings_win = tk.Toplevel(self.root)
        settings_win.title("Configurações")
        settings_win.geometry("320x450")
        settings_win.resizable(False, False)
        settings_win.configure(bg=self.panel_bg)
        settings_win.transient(self.root)
        settings_win.grab_set()
        
        # Garante que a janela de configurações também fique no topo se o Always on Top estiver ativo
        if self.always_on_top.get():
            settings_win.attributes("-topmost", True)
        
        # Centraliza a janela sobre a janela principal
        sw = self.root.winfo_x() + (self.root.winfo_width() // 2) - 160
        sh = self.root.winfo_y() + (self.root.winfo_height() // 2) - 225
        settings_win.geometry(f"320x450+{sw}+{sh}")
        
        # Título
        lbl_title = tk.Label(
            settings_win, text="⚙ CONFIGURAÇÕES", font=("Georgia", 11, "bold"),
            fg=self.accent_gold, bg=self.panel_bg
        )
        lbl_title.pack(pady=10)
        
        # 1. Opção de Escala
        scale_frame = tk.LabelFrame(
            settings_win, text=" Tamanho da Interface ", bg=self.panel_bg, fg=self.text_color,
            font=("Helvetica", 9, "bold"), bd=1, padx=10, pady=5
        )
        scale_frame.pack(padx=20, fill="x", pady=5)
        
        scale_var = tk.DoubleVar(value=self.ui_scale)
        
        opt_normal = tk.Radiobutton(
            scale_frame, text="Modo Normal (0.8x)", variable=scale_var, value=0.8,
            bg=self.panel_bg, fg=self.text_color, activebackground=self.panel_bg,
            activeforeground=self.text_color, font=("Helvetica", 9), selectcolor="#0E0F14"
        )
        opt_normal.pack(anchor="w", pady=2)
        
        opt_mini = tk.Radiobutton(
            scale_frame, text="Modo Escala Reduzida (0.5x)", variable=scale_var, value=0.5,
            bg=self.panel_bg, fg=self.text_color, activebackground=self.panel_bg,
            activeforeground=self.text_color, font=("Helvetica", 9), selectcolor="#0E0F14"
        )
        opt_mini.pack(anchor="w", pady=2)
        
        # 2. Opacidade Slider
        opac_frame = tk.LabelFrame(
            settings_win, text=" Opacidade da Janela ", bg=self.panel_bg, fg=self.text_color,
            font=("Helvetica", 9, "bold"), bd=1, padx=10, pady=5
        )
        opac_frame.pack(padx=20, fill="x", pady=5)
        
        # Função para alterar opacidade em tempo real
        def set_opacity(val):
            self.opacity.set(float(val))
            self.root.attributes("-alpha", float(val))
            
        slider = tk.Scale(
            opac_frame, from_=0.2, to=1.0, resolution=0.05, orient="horizontal",
            bg=self.panel_bg, fg=self.text_color, highlightbackground=self.panel_bg,
            activebackground=self.accent_gold, troughcolor="#0E0F14",
            command=set_opacity
        )
        slider.set(self.opacity.get())
        slider.pack(fill="x")
        
        # 3. Sempre no Topo Checkbox
        def toggle_top():
            is_top = self.always_on_top.get()
            self.root.attributes("-topmost", is_top)
            settings_win.attributes("-topmost", is_top)
            
        chk_top = tk.Checkbutton(
            settings_win, text="Manter Sempre no Topo (Always on Top)", variable=self.always_on_top,
            command=toggle_top, bg=self.panel_bg, fg=self.text_color, activebackground=self.panel_bg,
            activeforeground=self.text_color, selectcolor="#0E0F14", font=("Helvetica", 9)
        )
        chk_top.pack(pady=8)
        
        # 4. Diretório de Salvamento
        dir_frame = tk.LabelFrame(
            settings_win, text=" Diretório de Salvamento ", bg=self.panel_bg, fg=self.text_color,
            font=("Helvetica", 9, "bold"), bd=1, padx=10, pady=5
        )
        dir_frame.pack(padx=20, fill="x", pady=5)
        
        lbl_path = tk.Label(
            dir_frame, text=self.save_dir.get(), font=("Helvetica", 8),
            fg="#A8B2C1", bg=self.panel_bg, wraplength=260, justify="left"
        )
        lbl_path.pack(fill="x", pady=2)
        
        def change_dir():
            selected = filedialog.askdirectory(initialdir=self.save_dir.get())
            if selected:
                self.save_dir.set(selected)
                lbl_path.config(text=selected)
                
        btn_change = tk.Button(
            dir_frame, text="Alterar Diretório 📂", font=("Helvetica", 8, "bold"),
            bg="#2E3245", fg="#D2D6DC", activebackground="#45505C", activeforeground="white",
            relief="solid", bd=1, cursor="hand2", command=change_dir
        )
        btn_change.pack(pady=2)
        
        # Botão Fechar / Salvar
        btn_save = tk.Button(
            settings_win, text="Aplicar 💾", font=("Helvetica", 9, "bold"),
            bg=self.accent_gold, fg="#12131C", activebackground=self.accent_gold_hover,
            bd=0, cursor="hand2", width=12, height=1,
            command=lambda: [self.change_scale(scale_var.get()), settings_win.destroy()]
        )
        btn_save.pack(pady=10)

    def start_drag(self, event):
        self.drag_x = event.x
        self.drag_y = event.y

    def drag_window(self, event):
        # Apenas arrasta se o clique for na barra de título (y < 80 * scale)
        if event.y < int(80 * self.ui_scale):
            x = self.root.winfo_x() + (event.x - self.drag_x)
            y = self.root.winfo_y() + (event.y - self.drag_y)
            self.root.geometry(f"+{x}+{y}")

    def toggle_character(self, char_name):
        curr_val = self.chars[char_name].get()
        self.chars[char_name].set(not curr_val)
        self.draw_char_indicator(char_name)

    def draw_char_indicator(self, char_name):
        lbl = self.char_buttons[char_name]
        active = self.chars[char_name].get()
        img_name = "selector_active.png" if active else "selector_inactive.png"
        lbl.config(image=self.images[img_name])

    def check_ocr_status(self):
        if check_tesseract():
            self.lbl_ocr_indicator.config(text="OCR: Tesseract Ativo ✅", fg="#55FF55")
        else:
            self.lbl_ocr_indicator.config(
                text="OCR: Modo Simulação Ativo (Instale o Tesseract)", 
                fg="#FFA500", font=self.get_font("Helvetica", 8, "bold")
            )

    def select_exp_region(self):
        self.root.withdraw() 
        coords = select_screen_region(self.root, "Selecione a Região do Valor de EXP")
        self.root.deiconify() 
        
        if coords:
            self.exp_coords = coords
            val = read_numeric_region(coords, "exp")
            if val is not None:
                val_str = f"{val:,}".replace(",", ".")
                self.lbl_calib_exp.config(text=f"EXP: {val_str} ✅", fg="#55FF55")
                self.lbl_exp_coords.config(
                    text=f"Região EXP: Calibrada ✅ ({val_str})",
                    fg="#55FF55"
                )
                self.add_log_line(f"Região de EXP calibrada com sucesso. Valor detectado: {val_str}")
            else:
                self.lbl_calib_exp.config(text="EXP: FALHA ❌", fg="#FF5555")
                self.lbl_exp_coords.config(text="Região EXP: Falha ao ler valor ❌", fg="#FF5555")
                self.exp_coords = None
        else:
            messagebox.showwarning("Seleção Cancelada", "Nenhuma região selecionada para EXP.")

    def select_gold_region(self):
        self.root.withdraw() 
        coords = select_screen_region(self.root, "Selecione a Região do Valor de Gold")
        self.root.deiconify() 
        
        if coords:
            self.gold_coords = coords
            val = read_numeric_region(coords, "gold")
            if val is not None:
                val_str = f"{val:,}".replace(",", ".")
                self.lbl_calib_gold.config(text=f"GOLD: {val_str} ✅", fg="#55FF55")
                self.lbl_gold_coords.config(
                    text=f"Região Gold: Calibrada ✅ ({val_str})",
                    fg="#55FF55"
                )
                self.add_log_line(f"Região de Gold calibrada com sucesso. Valor detectado: {val_str}")
            else:
                self.lbl_calib_gold.config(text="GOLD: FALHA ❌", fg="#FF5555")
                self.lbl_gold_coords.config(text="Região Gold: Falha ao ler valor ❌", fg="#FF5555")
                self.gold_coords = None
        else:
            messagebox.showwarning("Seleção Cancelada", "Nenhuma região selecionada para Gold.")

    def minimize_window(self):
        """Minimiza a janela sem bordas de forma compatível com o Windows."""
        self.root.overrideredirect(False)
        self.root.update_idletasks()
        self.root.iconify()

    def on_window_map(self, event):
        """Restaura o estado sem bordas quando a janela é maximizada/mapeada de volta."""
        if event.widget == self.root:
            self.root.overrideredirect(True)

    def start_tracking(self):
        if not self.exp_coords and not self.gold_coords:
            messagebox.showerror(
                "Erro de Calibração", 
                "Por favor, calibre pelo menos uma região (EXP ou Gold) usando os botões superiores antes de iniciar."
            )
            return

        active_chars = [name for name, val in self.chars.items() if val.get()]
        
        # Cria a pasta da Run de forma única e incremental na pasta 'runs' baseada no diretório escolhido
        base_path = self.save_dir.get()
        runs_dir = os.path.join(base_path, "runs")
        if not os.path.exists(runs_dir):
            os.makedirs(runs_dir, exist_ok=True)
            
        run_idx = 1
        while os.path.exists(os.path.join(runs_dir, f"run_{run_idx:04d}")):
            run_idx += 1
            
        self.current_run_dir = os.path.join(runs_dir, f"run_{run_idx:04d}")
        os.makedirs(self.current_run_dir, exist_ok=True)
        self.current_run_id_str = f"ID:{run_idx:04d}"
        
        # Configura o limite de duração baseado no seletor da UI
        dur_text = self.cb_duration.get()
        if "15" in dur_text:
            self.tracker.max_duration = 15
        elif "30" in dur_text:
            self.tracker.max_duration = 30
        elif "1" in dur_text:
            self.tracker.max_duration = 60
        else:
            self.tracker.max_duration = 99999999  # Sem limite
            
        self.tracker.update_config(
            exp_coords=self.exp_coords,
            gold_coords=self.gold_coords,
            nivel=self.cb_nivel.get(),
            fase=self.cb_fase.get(),
            ato=self.cb_ato.get(),
            composicao=active_chars
        )
        
        self.tracker.start()
        self.btn_start.config(state="disabled")
        self.btn_stop.config(state="normal")
        self.btn_exp.config(state="disabled")
        self.btn_gold.config(state="disabled")

    def stop_tracking(self):
        self.tracker.stop()

    def on_tracker_stop(self):
        self.btn_start.config(state="normal")
        self.btn_stop.config(state="disabled")
        self.btn_exp.config(state="normal")
        self.btn_gold.config(state="normal")
        
        t = self.translations[self.lang.get()]
        self.lbl_stat_status.config(text=t["status_stopped"], fg="#A8B2C1")
        
        # Salva automaticamente o arquivo de run individual e o Histórico Geral ao parar a gravação
        if self.tracker.logs_history:
            try:
                base_path = self.save_dir.get()
                run_file = os.path.join(self.current_run_dir, "run.xlsx")
                general_file = os.path.join(base_path, "Histórico Geral.xlsx")
                
                # Salva a run específica
                export_to_excel(self.tracker.logs_history, filepath=run_file, force_session_id=self.current_run_id_str)
                # Salva e anexa no Histórico Geral do projeto
                export_to_excel(self.tracker.logs_history, filepath=general_file, force_session_id=self.current_run_id_str)
                
                self.add_log_line(f"--- Run gravada em '{run_file}' e salva no '{general_file}' ---")
            except Exception as e:
                self.add_log_line(f"[Erro] Falha ao exportar automaticamente: {e}")

    def add_log_line(self, text):
        self.log_text.insert(tk.END, text + "\n")
        self.log_text.see(tk.END)
        self.update_live_stats()

    def update_status(self, status_msg):
        t = self.translations[self.lang.get()]
        if status_msg == "Parado":
            msg = t["status_stopped"]
        elif "Iniciado" in status_msg:
            elapsed = status_msg.replace("Iniciado - Tempo Decorrido: ", "")
            msg = t["status_active"] + elapsed
        else:
            msg = t["status_title"] + status_msg
        self.lbl_stat_status.config(text=msg, fg="#CFA853")

    def update_live_stats(self):
        t = self.translations[self.lang.get()]
        if not self.tracker.logs_history:
            self.lbl_stat_exp.config(text=t["exp_g_zero"], fg="#A8B2C1")
            self.lbl_stat_gold.config(text=t["gold_g_zero"], fg="#A8B2C1")
            self.lbl_stat_exp_ph.config(text=t["exp_ph_zero"], fg="#A8B2C1")
            self.lbl_stat_gold_ph.config(text=t["gold_ph_zero"], fg="#A8B2C1")
            return
            
        history = self.tracker.logs_history
        valid_exps = [h["exp"] for h in history if h["exp"] is not None]
        if len(valid_exps) >= 2:
            diff_exp = valid_exps[-1] - valid_exps[0]
            val_str = f"{diff_exp:,}".replace(",", ".")
            self.lbl_stat_exp.config(text=t["exp_gained"].format(val_str), fg="#55FF55")
            
        valid_golds = [h["gold"] for h in history if h["gold"] is not None]
        if len(valid_golds) >= 2:
            diff_gold = valid_golds[-1] - valid_golds[0]
            val_str = f"{diff_gold:,}".replace(",", ".")
            self.lbl_stat_gold.config(text=t["gold_gained"].format(val_str), fg="#55FF55")
            
        # Atualiza as taxas por hora
        last_log = history[-1]
        exp_ph = last_log.get("exp_ph", 0)
        gold_ph = last_log.get("gold_ph", 0)
        
        val_exp_ph = f"{exp_ph:,}".replace(",", ".")
        val_gold_ph = f"{gold_ph:,}".replace(",", ".")
        
        self.lbl_stat_exp_ph.config(text=t["exp_ph"].format(val_exp_ph), fg="#55FF55")
        self.lbl_stat_gold_ph.config(text=t["gold_ph"].format(val_gold_ph), fg="#55FF55")

    def export_excel(self):
        if not self.tracker.logs_history:
            messagebox.showinfo("Exportar Excel", "Nenhum dado coletado para exportação.")
            return
            
        try:
            general_file = os.path.join(self.save_dir.get(), "Histórico Geral.xlsx")
            filepath = export_to_excel(self.tracker.logs_history, filepath=general_file, force_session_id=getattr(self, "current_run_id_str", None))
            messagebox.showinfo("Sucesso", f"Histórico exportado com sucesso para:\n{filepath}")
        except Exception as e:
            messagebox.showerror("Erro ao Exportar", f"Não foi possível salvar o arquivo Excel:\n{e}")

    def reset_app(self):
        if self.tracker.running:
            self.stop_tracking()
            
        self.exp_coords = None
        self.gold_coords = None
        
        self.lbl_calib_exp.config(text="EXP: INCOMPLETE ❌", fg="#FF5555")
        self.lbl_calib_gold.config(text="GOLD: INCOMPLETE ❌", fg="#FF5555")
        
        self.lbl_exp_coords.config(text="Região EXP: Não Selecionada ❌", fg="#A8B2C1")
        self.lbl_gold_coords.config(text="Região Gold: Não Selecionada ❌", fg="#A8B2C1")
        
        self.lbl_stat_status.config(text="Status: Parado", fg="#A8B2C1")
        self.lbl_stat_exp.config(text="EXP Ganha: 0", fg="#A8B2C1")
        self.lbl_stat_exp_ph.config(text="EXP/h: 0", fg="#A8B2C1")
        self.lbl_stat_gold.config(text="Gold Ganho: 0", fg="#A8B2C1")
        self.lbl_stat_gold_ph.config(text="Gold/h: 0", fg="#A8B2C1")
        
        self.tracker.logs_history = []
        
        for char_name in self.chars:
            self.chars[char_name].set(False)
            self.draw_char_indicator(char_name)
            
        self.cb_nivel.set("Normal")
        self.cb_fase.set("Fase 2")
        self.cb_ato.set("Ato 1")
        self.cb_duration.set("Endless")
        self.save_dir.set(os.path.abspath("."))
        
        self.log_text.delete("1.0", tk.END)
        self.add_log_line("--- Aplicativo Resetado com Sucesso ---")

    def open_excel_folder(self):
        try:
            folder = os.path.abspath(self.save_dir.get())
            if os.path.exists(folder):
                os.startfile(folder)
            else:
                messagebox.showerror("Erro", "A pasta do arquivo não foi localizada.")
        except Exception as e:
            messagebox.showerror("Erro ao abrir pasta", f"Não foi possível abrir a pasta:\n{e}")

    def open_dashboard(self):
        """Abre uma janela detalhada de Dashboard para análise das runs anteriores gravadas no Excel Histórico Geral."""
        import openpyxl
        
        dash_win = tk.Toplevel(self.root)
        dash_win.title("Dashboard de Progresso - THB")
        dash_win.geometry("900x680")
        dash_win.resizable(False, False)
        dash_win.configure(bg=self.panel_bg)
        dash_win.transient(self.root)
        dash_win.grab_set()
        
        # Garante que fique no topo se o Always on Top estiver ativo
        if self.always_on_top.get():
            dash_win.attributes("-topmost", True)
            
        # Centraliza a janela
        sw = self.root.winfo_x() + (self.root.winfo_width() // 2) - 450
        sh = self.root.winfo_y() + (self.root.winfo_height() // 2) - 340
        dash_win.geometry(f"900x680+{sw}+{sh}")
        
        # Título Superior
        lbl_title = tk.Label(
            dash_win, text="📊 DASHBOARD DE HISTÓRICO DE RUNS", font=("Georgia", 14, "bold"),
            fg=self.accent_gold, bg=self.panel_bg
        )
        lbl_title.pack(pady=15)
        
        # Carrega dados do Excel Geral
        runs_data = {}
        excel_path = os.path.join(self.save_dir.get(), "Histórico Geral.xlsx")
        if os.path.exists(excel_path):
            try:
                wb = openpyxl.load_workbook(excel_path, read_only=True)
                ws = wb.active
                rows = list(ws.iter_rows(values_only=True))
                if len(rows) > 1:
                    for r in rows[1:]:
                        if not r or len(r) < 13 or r[0] is None:
                            continue
                        run_id = str(r[0])
                        if run_id not in runs_data:
                            runs_data[run_id] = []
                        runs_data[run_id].append({
                            "timestamp": r[1],
                            "tempo_decorrido": r[2],
                            "exp": r[3],
                            "diff_exp": r[4],
                            "exp_ph": r[5],
                            "gold": r[6],
                            "diff_gold": r[7],
                            "gold_ph": r[8],
                            "nivel": r[9],
                            "fase": r[10],
                            "ato": r[11],
                            "composicao": r[12]
                        })
            except Exception as e:
                messagebox.showerror("Erro ao carregar dados", f"Não foi possível ler Histórico Geral.xlsx:\n{e}")
                
        # Caso não haja dados
        if not runs_data:
            lbl_empty = tk.Label(
                dash_win, text="Nenhum histórico de Runs encontrado.\nInicie e pare o monitoramento para que a primeira Run seja gravada.",
                font=("Helvetica", 11, "bold"), fg=self.text_color, bg=self.panel_bg
            )
            lbl_empty.pack(expand=True)
            return

        # Frame de Filtros
        filter_frame = tk.Frame(dash_win, bg=self.panel_bg)
        filter_frame.pack(fill="x", padx=25, pady=5)
        
        tk.Label(
            filter_frame, text="Selecionar Run ID:", font=("Helvetica", 10, "bold"),
            fg=self.accent_gold, bg=self.panel_bg
        ).pack(side="left", padx=5)
        
        # Ordena IDs decrescentes para mostrar as mais recentes primeiro
        run_ids = sorted(list(runs_data.keys()), reverse=True)
        cb_run_id = ttk.Combobox(filter_frame, values=run_ids, width=12, state="readonly", font=("Helvetica", 10))
        cb_run_id.set(run_ids[0])
        cb_run_id.pack(side="left", padx=5)
        
        # Painel Grid de Resumo (Cards)
        summary_grid = tk.Frame(dash_win, bg=self.panel_bg)
        summary_grid.pack(fill="x", padx=25, pady=15)
        
        # Estilos dos Cards
        card_style = {"bg": "#111219", "bd": 1, "relief": "solid", "padx": 10, "pady": 8}
        lbl_card_title_style = {"font": ("Helvetica", 9, "bold"), "fg": self.accent_gold, "bg": "#111219"}
        lbl_card_val_style = {"font": ("Helvetica", 10, "bold"), "fg": self.text_color, "bg": "#111219"}
        
        # Card 1: Geral
        card1 = tk.Frame(summary_grid, **card_style)
        card1.grid(row=0, column=0, padx=5, sticky="nsew")
        tk.Label(card1, text="RUN ID", **lbl_card_title_style).pack(anchor="w")
        lbl_run_val = tk.Label(card1, text="---", **lbl_card_val_style)
        lbl_run_val.pack(anchor="w")
        tk.Label(card1, text="DURAÇÃO FINAL", **lbl_card_title_style).pack(anchor="w", pady=(5,0))
        lbl_dur_val = tk.Label(card1, text="---", **lbl_card_val_style)
        lbl_dur_val.pack(anchor="w")
        
        # Card 2: Configuração
        card2 = tk.Frame(summary_grid, **card_style)
        card2.grid(row=0, column=1, padx=5, sticky="nsew")
        tk.Label(card2, text="NÍVEL | FASE | ATO", **lbl_card_title_style).pack(anchor="w")
        lbl_nivel_val = tk.Label(card2, text="---", **lbl_card_val_style)
        lbl_nivel_val.pack(anchor="w")
        tk.Label(card2, text="COMPOSIÇÃO ATIVA", **lbl_card_title_style).pack(anchor="w", pady=(5,0))
        lbl_comp_val = tk.Label(card2, text="---", **lbl_card_val_style)
        lbl_comp_val.pack(anchor="w")
        
        # Card 3: EXP Stats
        card3 = tk.Frame(summary_grid, **card_style)
        card3.grid(row=0, column=2, padx=5, sticky="nsew")
        tk.Label(card3, text="EXP INICIAL", **lbl_card_title_style).pack(anchor="w")
        lbl_exp_ini_val = tk.Label(card3, text="---", **lbl_card_val_style)
        lbl_exp_ini_val.pack(anchor="w")
        tk.Label(card3, text="TOTAL EXP OBTIDA", **lbl_card_title_style).pack(anchor="w", pady=(5,0))
        lbl_exp_gain_val = tk.Label(card3, text="---", font=("Helvetica", 10, "bold"), fg="#55FF55", bg="#111219")
        lbl_exp_gain_val.pack(anchor="w")
        
        # Card 4: Gold Stats
        card4 = tk.Frame(summary_grid, **card_style)
        card4.grid(row=0, column=3, padx=5, sticky="nsew")
        tk.Label(card4, text="GOLD INICIAL", **lbl_card_title_style).pack(anchor="w")
        lbl_gold_ini_val = tk.Label(card4, text="---", **lbl_card_val_style)
        lbl_gold_ini_val.pack(anchor="w")
        tk.Label(card4, text="TOTAL GOLD OBTIDO", **lbl_card_title_style).pack(anchor="w", pady=(5,0))
        lbl_gold_gain_val = tk.Label(card4, text="---", font=("Helvetica", 10, "bold"), fg="#55FF55", bg="#111219")
        lbl_gold_gain_val.pack(anchor="w")
        
        summary_grid.columnconfigure((0,1,2,3), weight=1)
        
        # Detalhe da Tabela de Registros
        table_frame = tk.Frame(dash_win, bg=self.panel_bg, bd=1, relief="solid")
        table_frame.pack(fill="both", expand=True, padx=25, pady=(0, 20))
        
        # Configuração do Estilo Treeview para tema escuro
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Treeview",
            background="#111219",
            fieldbackground="#111219",
            foreground="#D2D6DC",
            font=("Helvetica", 9),
            rowheight=22
        )
        style.configure(
            "Treeview.Heading",
            background="#1E202B",
            foreground=self.accent_gold,
            font=("Helvetica", 9, "bold"),
            borderwidth=1
        )
        
        columns = ("hora", "tempo_dec", "exp_val", "exp_diff", "exph", "gold_val", "gold_diff", "goldh")
        tree = ttk.Treeview(table_frame, columns=columns, show="headings", style="Treeview")
        
        tree.heading("hora", text="Hora")
        tree.heading("tempo_dec", text="Tempo Dec.")
        tree.heading("exp_val", text="EXP Atual")
        tree.heading("exp_diff", text="EXP Gained")
        tree.heading("exph", text="EXP/h")
        tree.heading("gold_val", text="Gold Atual")
        tree.heading("gold_diff", text="Gold Gained")
        tree.heading("goldh", text="Gold/h")
        
        tree.column("hora", width=70, anchor="center")
        tree.column("tempo_dec", width=80, anchor="center")
        tree.column("exp_val", width=110, anchor="w")
        tree.column("exp_diff", width=95, anchor="w")
        tree.column("exph", width=95, anchor="w")
        tree.column("gold_val", width=110, anchor="w")
        tree.column("gold_diff", width=95, anchor="w")
        tree.column("goldh", width=95, anchor="w")
        
        tree.pack(side="left", fill="both", expand=True)
        
        scr = tk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
        scr.pack(side="right", fill="y")
        tree.configure(yscrollcommand=scr.set)
        
        # Callback para atualizar dashboard ao trocar ID
        def update_run_view(event=None):
            run_id = cb_run_id.get()
            if not run_id or run_id not in runs_data:
                return
                
            run_logs = runs_data[run_id]
            if not run_logs:
                return
                
            first_log = run_logs[0]
            last_log = run_logs[-1]
            
            # 1. Informações Básicas
            lbl_run_val.config(text=run_id)
            lbl_nivel_val.config(text=f"{first_log['nivel']} | {first_log['fase']} | {first_log['ato']}")
            lbl_comp_val.config(text=first_log['composicao'])
            
            # 2. Duração Final
            duration_str = last_log.get('tempo_decorrido', '')
            if not duration_str:
                duration_str = "---"
            lbl_dur_val.config(text=f"{duration_str} Min")
            
            # 3. EXP
            try:
                start_exp = int(first_log['exp'] or 0)
                end_exp = int(last_log['exp'] or 0)
                exp_gained = end_exp - start_exp
            except Exception:
                start_exp, exp_gained = 0, 0
            lbl_exp_ini_val.config(text=f"{start_exp:,}".replace(",", "."))
            lbl_exp_gain_val.config(text=f"+{exp_gained:,}".replace(",", "."))
            
            # 4. Gold
            try:
                start_gold = int(first_log['gold'] or 0)
                end_gold = int(last_log['gold'] or 0)
                gold_gained = end_gold - start_gold
            except Exception:
                start_gold, gold_gained = 0, 0
            lbl_gold_ini_val.config(text=f"{start_gold:,}".replace(",", "."))
            lbl_gold_gain_val.config(text=f"+{gold_gained:,}".replace(",", "."))
            
            # 5. Preenche a tabela detalhada
            tree.delete(*tree.get_children())
            for log in run_logs:
                time_only = log['timestamp'].split()[-1] if log['timestamp'] else "---"
                tempo_dec = log['tempo_decorrido'] if log['tempo_decorrido'] else "---"
                
                exp_v = f"{log['exp']:,}".replace(",", ".") if log['exp'] is not None else "---"
                diff_e = f"+{log['diff_exp']:,}".replace(",", ".") if log['diff_exp'] is not None else "---"
                exp_h = f"+{log['exp_ph']:,}".replace(",", ".") if log['exp_ph'] is not None else "---"
                
                gold_v = f"{log['gold']:,}".replace(",", ".") if log['gold'] is not None else "---"
                diff_g = f"+{log['diff_gold']:,}".replace(",", ".") if log['diff_gold'] is not None else "---"
                gold_h = f"+{log['gold_ph']:,}".replace(",", ".") if log['gold_ph'] is not None else "---"
                
                tree.insert("", "end", values=(
                    time_only,
                    tempo_dec,
                    exp_v,
                    diff_e,
                    exp_h,
                    gold_v,
                    diff_g,
                    gold_h
                ))
                
        cb_run_id.bind("<<ComboboxSelected>>", update_run_view)
        update_run_view()

    def open_help(self):
        """Abre uma janela de ajuda e informações gerais sobre a calculadora."""
        help_win = tk.Toplevel(self.root)
        help_win.title("Ajuda & Informações")
        help_win.geometry("450x420")
        help_win.resizable(False, False)
        help_win.configure(bg=self.panel_bg)
        help_win.transient(self.root)
        help_win.grab_set()
        
        # Garante que fique no topo se o Always on Top estiver ativo
        if self.always_on_top.get():
            help_win.attributes("-topmost", True)
            
        # Centraliza a janela
        sw = self.root.winfo_x() + (self.root.winfo_width() // 2) - 225
        sh = self.root.winfo_y() + (self.root.winfo_height() // 2) - 210
        help_win.geometry(f"450x420+{sw}+{sh}")
        
        # Título
        lbl_title = tk.Label(
            help_win, text="📖 GUIA DE AJUDA & INFORMAÇÕES", font=("Georgia", 12, "bold"),
            fg=self.accent_gold, bg=self.panel_bg
        )
        lbl_title.pack(pady=15)
        
        # Guia de Uso
        guide_frame = tk.LabelFrame(
            help_win, text=" Como Usar a Calculadora ", bg=self.panel_bg, fg=self.text_color,
            font=("Helvetica", 9, "bold"), bd=1, padx=15, pady=10
        )
        guide_frame.pack(padx=20, fill="x", pady=5)
        
        instructions = (
            "1. Clique nos botões de calibração superiores para selecionar\n"
            "   a região da tela onde está a EXP e/ou o Gold.\n"
            "2. Escolha o Nível (dificuldade), Fase, Ato e a composição\n"
            "   dos personagens ativos na esquerda.\n"
            "3. Defina o tempo de duração da run (15s, 30s, 1m ou Endless).\n"
            "4. Clique em Iniciar. Os dados serão atualizados em tempo real.\n"
            "5. Ao Parar, os arquivos são exportados automaticamente.\n"
            "6. Visualize os dados e médias das runs anteriores no botão 📊."
        )
        
        lbl_inst = tk.Label(
            guide_frame, text=instructions, font=("Helvetica", 9),
            fg="#A8B2C1", bg=self.panel_bg, justify="left"
        )
        lbl_inst.pack(fill="x")
        
        # Links e Versão
        info_frame = tk.Frame(help_win, bg=self.panel_bg)
        info_frame.pack(fill="x", padx=20, pady=10)
        
        tk.Label(
            info_frame, text="Versão do Aplicativo: v1.0.0", font=("Helvetica", 9, "bold"),
            fg=self.text_color, bg=self.panel_bg
        ).pack(anchor="w", padx=5, pady=2)
        
        tk.Label(
            info_frame, text="Vídeos / Tutoriais do YouTube: (Breve link disponível)", font=("Helvetica", 9),
            fg="#FFA500", bg=self.panel_bg
        ).pack(anchor="w", padx=5, pady=2)
        
        # Créditos no Fim da Página
        lbl_credits = tk.Label(
            help_win, text="feito por Misteremio", font=("Georgia", 10, "italic"),
            fg=self.accent_gold, bg=self.panel_bg
        )
        lbl_credits.pack(side="bottom", pady=15)

    def open_language_selector(self):
        """Abre uma janela flutuante para escolher o idioma do aplicativo."""
        lang_win = tk.Toplevel(self.root)
        lang_win.title("Idioma / Language / Idioma")
        lang_win.geometry("280x280")
        lang_win.resizable(False, False)
        lang_win.configure(bg=self.panel_bg)
        lang_win.transient(self.root)
        lang_win.grab_set()
        
        if self.always_on_top.get():
            lang_win.attributes("-topmost", True)
            
        sw = self.root.winfo_x() + (self.root.winfo_width() // 2) - 140
        sh = self.root.winfo_y() + (self.root.winfo_height() // 2) - 140
        lang_win.geometry(f"280x280+{sw}+{sh}")
        
        lbl_title = tk.Label(
            lang_win, text="🌐 SELECIONAR IDIOMA", font=("Georgia", 11, "bold"),
            fg=self.accent_gold, bg=self.panel_bg
        )
        lbl_title.pack(pady=15)
        
        languages = ["Pt-br", "Inglês", "Espanhol", "Japonês", "Russo"]
        
        for lang_opt in languages:
            btn_opt = tk.Button(
                lang_win, text=lang_opt, font=("Helvetica", 9, "bold"),
                bg="#2E3245", fg="#D2D6DC", activebackground="#45505C", activeforeground="white",
                relief="solid", bd=1, cursor="hand2", width=18,
                command=lambda l=lang_opt: [self.lang.set(l), self.update_ui_translations(), lang_win.destroy()]
            )
            btn_opt.pack(pady=4)

    def show_language_selector_startup(self):
        """Abre uma janela de seleção de idioma antes de carregar a UI principal."""
        lang_win = tk.Toplevel(self.root)
        lang_win.title("Idioma / Language")
        lang_win.geometry("300x320")
        lang_win.resizable(False, False)
        lang_win.configure(bg=self.panel_bg)
        
        # Garante que ao fechar a janela de idioma o app inteiro feche
        def on_close_lang():
            lang_win.destroy()
            self.root.destroy()
            
        lang_win.protocol("WM_DELETE_WINDOW", on_close_lang)
        
        # Centraliza a janela na tela
        sw = (lang_win.winfo_screenwidth() // 2) - 150
        sh = (lang_win.winfo_screenheight() // 2) - 160
        lang_win.geometry(f"300x320+{sw}+{sh}")
        
        lbl_title = tk.Label(
            lang_win, text="⚔ CHOOSE LANGUAGE ⚔\n(SELECIONAR IDIOMA)", font=("Georgia", 11, "bold"),
            fg=self.accent_gold, bg=self.panel_bg, justify="center"
        )
        lbl_title.pack(pady=20)
        
        languages = ["Pt-br", "Inglês", "Espanhol", "Japonês", "Russo"]
        
        def select_lang(l):
            self.lang.set(l)
            lang_win.destroy()
            self.setup_ui()
            self.check_ocr_status()
            self.center_window()
            self.root.deiconify()
            
        for lang_opt in languages:
            btn_opt = tk.Button(
                lang_win, text=lang_opt, font=("Helvetica", 9, "bold"),
                bg="#2E3245", fg="#D2D6DC", activebackground="#45505C", activeforeground="white",
                relief="solid", bd=1, cursor="hand2", width=20,
                command=lambda l=lang_opt: select_lang(l)
            )
            btn_opt.pack(pady=5)

    def update_ui_translations(self):
        """Atualiza dinamicamente as traduções de todos os elementos estáticos e mutáveis na tela, adotando visualização sem PNG para idiomas que não sejam Pt-br."""
        t = self.translations[self.lang.get()]
        scale = self.ui_scale
        
        # Condiciona botões entre PNG (Pt-br) e Layout sem PNG Texturizado (outros idiomas)
        if self.lang.get() == "Pt-br":
            self.btn_exp.config(image=self.images["btn_calc_exp.png"], text="", compound="none", relief="flat", bd=0, bg="#191B24", activebackground="#252733", width=0, height=0)
            self.btn_gold.config(image=self.images["btn_calc_gold.png"], text="", compound="none", relief="flat", bd=0, bg="#191B24", activebackground="#252733", width=0, height=0)
            self.btn_start.config(image=self.images["btn_start.png"], text="", compound="none", relief="flat", bd=0, bg="#1B1D28", activebackground="#252733", width=0, height=0)
            self.btn_stop.config(image=self.images["btn_stop.png"], text="", compound="none", relief="flat", bd=0, bg="#1B1D28", activebackground="#252733", width=0, height=0)
            self.btn_excel_img.config(image=self.images["btn_save_csv.png"], text="", compound="none", relief="flat", bd=0, bg="#1B1D28", activebackground="#252733", width=0, height=0)
        else:
            # Layout sem PNG, com borda sólida e cores temáticas elegantes
            self.btn_exp.config(image=self.pixel_img, text=t["btn_calib_exp"], compound="center", relief="solid", bd=1, bg="#2E3245", fg="#D2D6DC", font=self.get_font("Helvetica", 8, "bold"), activebackground="#45505C", activeforeground="white", width=int(221 * scale), height=int(62 * scale))
            self.btn_gold.config(image=self.pixel_img, text=t["btn_calib_gold"], compound="center", relief="solid", bd=1, bg="#2E3245", fg="#D2D6DC", font=self.get_font("Helvetica", 8, "bold"), activebackground="#45505C", activeforeground="white", width=int(221 * scale), height=int(62 * scale))
            self.btn_start.config(image=self.pixel_img, text=t["btn_start_txt"], compound="center", relief="solid", bd=1, bg="#2E3245", fg="#55FF55", font=self.get_font("Helvetica", 8, "bold"), activebackground="#45505C", activeforeground="white", width=int(120 * scale), height=int(34 * scale))
            self.btn_stop.config(image=self.pixel_img, text=t["btn_stop_txt"], compound="center", relief="solid", bd=1, bg="#2E3245", fg="#FF5555", font=self.get_font("Helvetica", 8, "bold"), activebackground="#45505C", activeforeground="white", width=int(120 * scale), height=int(34 * scale))
            self.btn_excel_img.config(image=self.pixel_img, text="💾", compound="center", relief="solid", bd=1, bg="#2E3245", fg="#D2D6DC", font=self.get_font("Helvetica", 8, "bold"), activebackground="#45505C", activeforeground="white", width=int(32 * scale), height=int(34 * scale))
            
        # Cabeçalhos comboboxes
        if hasattr(self, "lbl_nivel_title"):
            self.lbl_nivel_title.config(text=t["nivel"])
        if hasattr(self, "lbl_fase_title"):
            self.lbl_fase_title.config(text=t["fase"])
        if hasattr(self, "lbl_ato_title"):
            self.lbl_ato_title.config(text=t["ato"])
            
        # Duração run e Botão Reset
        if hasattr(self, "lbl_dur_title"):
            self.lbl_dur_title.config(text=t["duracao"])
        if hasattr(self, "btn_reset"):
            self.btn_reset.config(text=t["reset"])
            
        # Excel e downloads
        if hasattr(self, "lbl_excel_txt"):
            self.lbl_excel_txt.config(text=t["download"])
        if hasattr(self, "btn_open_folder"):
            self.btn_open_folder.config(text=t["open_folder"])
            
        # Status de calibração na tela (esquerda/direita)
        if hasattr(self, "lbl_calib_exp"):
            if self.exp_coords:
                val = read_numeric_region(self.exp_coords, "exp")
                val_str = f"{val:,}".replace(",", ".") if val is not None else "OK"
                self.lbl_calib_exp.config(text=f"EXP: {val_str} ✅", fg="#55FF55")
            else:
                self.lbl_calib_exp.config(text="EXP: INCOMPLETE ❌" if self.lang.get() == "Pt-br" else "EXP: INCOMPLETE ❌", fg="#FF5555")
                
        if hasattr(self, "lbl_calib_gold"):
            if self.gold_coords:
                val = read_numeric_region(self.gold_coords, "gold")
                val_str = f"{val:,}".replace(",", ".") if val is not None else "OK"
                self.lbl_calib_gold.config(text=f"GOLD: {val_str} ✅", fg="#55FF55")
            else:
                self.lbl_calib_gold.config(text="GOLD: INCOMPLETE ❌" if self.lang.get() == "Pt-br" else "GOLD: INCOMPLETE ❌", fg="#FF5555")
                
        # Coordenadas
        if hasattr(self, "lbl_exp_coords"):
            if self.exp_coords:
                val = read_numeric_region(self.exp_coords, "exp")
                val_str = f"{val:,}".replace(",", ".") if val is not None else "OK"
                self.lbl_exp_coords.config(text=t["exp_calibrated"].format(val_str), fg="#55FF55")
            else:
                self.lbl_exp_coords.config(text=t["exp_not_selected"], fg="#A8B2C1")
                
        if hasattr(self, "lbl_gold_coords"):
            if self.gold_coords:
                val = read_numeric_region(self.gold_coords, "gold")
                val_str = f"{val:,}".replace(",", ".") if val is not None else "OK"
                self.lbl_gold_coords.config(text=t["gold_calibrated"].format(val_str), fg="#55FF55")
            else:
                self.lbl_gold_coords.config(text=t["gold_not_selected"], fg="#A8B2C1")
                
        # OCR
        if hasattr(self, "lbl_ocr_indicator"):
            if check_tesseract():
                self.lbl_ocr_indicator.config(text=t["ocr_active"], fg="#55FF55")
            else:
                self.lbl_ocr_indicator.config(text=t["ocr_simulated"], fg="#FFA500")
                
        # Status de monitoramento
        if hasattr(self, "lbl_stat_status"):
            if not self.tracker.running:
                self.lbl_stat_status.config(text=t["status_stopped"], fg="#A8B2C1")
            else:
                # Atualizará automaticamente via loop de status, mas deixamos coerente
                self.lbl_stat_status.config(text=t["status_title"] + "Active" if self.lang.get() == "Inglês" else "Ativo", fg="#CFA853")

    def open_help(self):
        """Abre uma janela de ajuda e informações gerais sobre a calculadora, incluindo futuras atualizações."""
        help_win = tk.Toplevel(self.root)
        help_win.title("Ajuda & Informações")
        help_win.geometry("500x690")
        help_win.resizable(False, False)
        help_win.configure(bg=self.panel_bg)
        help_win.transient(self.root)
        help_win.grab_set()
        
        if self.always_on_top.get():
            help_win.attributes("-topmost", True)
            
        sw = self.root.winfo_x() + (self.root.winfo_width() // 2) - 250
        sh = self.root.winfo_y() + (self.root.winfo_height() // 2) - 345
        help_win.geometry(f"500x690+{sw}+{sh}")
        
        t = self.translations[self.lang.get()]
        
        # Título
        lbl_title = tk.Label(
            help_win, text=t["help_title"], font=("Georgia", 12, "bold"),
            fg=self.accent_gold, bg=self.panel_bg
        )
        lbl_title.pack(pady=15)
        
        # Guia de Uso
        guide_frame = tk.LabelFrame(
            help_win, text=" Guia de Utilização " if self.lang.get() == "Pt-br" else " How to Use ", 
            bg=self.panel_bg, fg=self.text_color, font=("Helvetica", 9, "bold"), bd=1, padx=15, pady=5
        )
        guide_frame.pack(padx=20, fill="x", pady=5)
        
        # Seleciona instruções no idioma correto
        if self.lang.get() == "Inglês":
            instructions = (
                "1. Click the top calibration buttons to select regions for EXP/Gold.\n"
                "2. Choose Difficulty, Phase, Act, and active characters.\n"
                "3. Define the run duration limit (15s, 30s, 1m, or Endless).\n"
                "4. Click Start to track values in real-time.\n"
                "5. Values are exported automatically upon stopping."
            )
        elif self.lang.get() == "Espanhol":
            instructions = (
                "1. Haga clic en calibrar para seleccionar las regiones de EXP/Oro.\n"
                "2. Elija Nivel, Fase, Acto y composición de personajes.\n"
                "3. Configure la duración del run (15s, 30s, 1m o Endless).\n"
                "4. Inicie el monitor. Los datos se exportarán al detener."
            )
        elif self.lang.get() == "Japonês":
            instructions = (
                "1. 上部のボタンを押してEXP・ゴールドの領域を選択します。\n"
                "2. 難易度、フェーズ、アクト、使用キャラを選択します。\n"
                "3. ラン時間を選択し（15秒、30秒、1分、無限）開始します。\n"
                "4. 停止時にデータはExcelに自動保存されます。"
            )
        elif self.lang.get() == "Russo":
            instructions = (
                "1. Нажмите калибровку для выбора областей Опыта и Золота.\n"
                "2. Выберите Уровень, Фазу, Акт и состав персонажей.\n"
                "3. Установите время сессии (15с, 30с, 1м или Endless).\n"
                "4. Запустите трекер. Данные сохранятся при остановке."
            )
        else: # Pt-br
            instructions = (
                "1. Clique nos botões de calibração superiores para selecionar\n"
                "   a região da tela onde está a EXP e/ou o Gold.\n"
                "2. Escolha o Nível, Fase, Ato e composição dos personagens.\n"
                "3. Defina a duração da run (15s, 30s, 1m ou Endless) e clique em Iniciar.\n"
                "4. Os dados serão atualizados em tempo real e exportados ao Parar."
            )
            
        lbl_inst = tk.Label(guide_frame, text=instructions, font=("Helvetica", 9), fg="#A8B2C1", bg=self.panel_bg, justify="left")
        lbl_inst.pack(fill="x", pady=2)

        # SEÇÃO TESSERACT OCR
        tess_frame = tk.LabelFrame(
            help_win, text=" OCR Engine (Tesseract) " if self.lang.get() == "Inglês" else " Motor OCR (Tesseract) ",
            bg=self.panel_bg, fg=self.text_color, font=("Helvetica", 9, "bold"), bd=1, padx=15, pady=5
        )
        tess_frame.pack(padx=20, fill="x", pady=5)

        if self.lang.get() == "Inglês":
            tess_desc = (
                "Tesseract OCR is the AI engine that reads numbers on screen.\n"
                "If values do not update, make sure Tesseract is installed\n"
                "and correctly configured in your system."
            )
            tess_lbl_link = "Official Documentation 🌐"
        elif self.lang.get() == "Espanhol":
            tess_desc = (
                "Tesseract OCR es el motor de IA que lee los números en pantalla.\n"
                "Si los valores no se actualizan, asegúrese de que esté instalado\n"
                "y configurado en su sistema."
            )
            tess_lbl_link = "Documentación Oficial 🌐"
        elif self.lang.get() == "Japonês":
            tess_desc = (
                "Tesseract OCRは画面の数値を読み取るAIエンジンです。\n"
                "数値が更新されない場合は、Windowsにインストールされ、\n"
                "正しく設定されているか確認してください。"
            )
            tess_lbl_link = "公式ドキュメント 🌐"
        elif self.lang.get() == "Russo":
            tess_desc = (
                "Tesseract OCR — это движок ИИ для чтения цифр на экране.\n"
                "Если значения не обновляются, убедитесь, что Tesseract\n"
                "установлен и правильно настроен в вашей системе."
            )
            tess_lbl_link = "Официальная документация 🌐"
        else: # Pt-br
            tess_desc = (
                "O Tesseract OCR é o motor de inteligência artificial que lê os\n"
                "números na tela. Caso os valores não atualizem, certifique-se\n"
                "de que ele esteja instalado no Windows e configurado."
            )
            tess_lbl_link = "Documentação Oficial 🌐"

        lbl_tess = tk.Label(tess_frame, text=tess_desc, font=("Helvetica", 9), fg="#A8B2C1", bg=self.panel_bg, justify="left")
        lbl_tess.pack(fill="x", pady=2)

        lbl_tess_link = tk.Label(
            tess_frame, text=tess_lbl_link, font=("Helvetica", 9, "underline"),
            fg="#FFA500", bg=self.panel_bg, cursor="hand2"
        )
        lbl_tess_link.pack(anchor="w", pady=2)
        lbl_tess_link.bind("<Button-1>", lambda e: webbrowser.open("https://github.com/tesseract-ocr/tesseract"))
        
        # FUTURAS ATUALIZAÇÕES
        future_frame = tk.LabelFrame(
            help_win, text=" Futuras Atualizações " if self.lang.get() == "Pt-br" else " Future Updates ",
            bg=self.panel_bg, fg=self.text_color, font=("Helvetica", 9, "bold"), bd=1, padx=15, pady=5
        )
        future_frame.pack(padx=20, fill="x", pady=5)
        
        if self.lang.get() == "Inglês":
            future_text = (
                "• Interactive Dashboard\n"
                "• Stats Comparator / Comparison tools\n"
                "• Run Highlights\n"
                "• Trending Items: Tracks hot market items and shows map drops."
            )
        elif self.lang.get() == "Espanhol":
            future_text = (
                "• Dashboard interactivo\n"
                "• Comparador de Estadísticas\n"
                "• Highlights (Destacados)\n"
                "• Items de Tendencia: Identifica items en alza y mapas para farmear."
            )
        elif self.lang.get() == "Japonês":
            future_text = (
                "• インタラクティブダッシュボード\n"
                "• 統計の比較機能\n"
                "• ハイライト表示\n"
                "• トレンドアイテム：人気のある市場アイテムとマップドロップを表示。"
            )
        elif self.lang.get() == "Russo":
            future_text = (
                "• Интерактивная Панель управления\n"
                "• Сравнитель статистики / Анализ\n"
                "• Лучшие моменты (Highlights)\n"
                "• Популярные товары: Тренд рынка и карты выпадения."
            )
        else: # Pt-br
            future_text = (
                "• Dashboard interativo\n"
                "• Comparador de Estatísticas\n"
                "• Highlights (Destaques da run)\n"
                "• Trending Items: Identificação de itens em alta no mercado e indicações\n"
                "  de quais mapas você pode farmar cada item."
            )
            
        lbl_future = tk.Label(future_frame, text=future_text, font=("Helvetica", 9), fg="#A8B2C1", bg=self.panel_bg, justify="left")
        lbl_future.pack(fill="x", pady=2)
        
        # Info e YouTube links
        info_frame = tk.Frame(help_win, bg=self.panel_bg)
        info_frame.pack(fill="x", padx=20, pady=5)
        
        tk.Label(info_frame, text=t["help_version"], font=("Helvetica", 9, "bold"), fg=self.text_color, bg=self.panel_bg).pack(anchor="w", padx=5)
        tk.Label(info_frame, text=t["help_youtube"], font=("Helvetica", 9), fg="#FFA500", bg=self.panel_bg).pack(anchor="w", padx=5)
        
        # Créditos no Fim da Página
        lbl_credits = tk.Label(
            help_win, text=t["help_credits"], font=("Georgia", 10, "italic"),
            fg=self.accent_gold, bg=self.panel_bg
        )
        lbl_credits.pack(side="bottom", pady=10)

    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = MainWindow()
    app.run()
