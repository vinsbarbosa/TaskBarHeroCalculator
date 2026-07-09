import time
import datetime
import threading
from core.ocr_processor import read_numeric_region

class ProgressTracker:
    def __init__(self, log_callback=None, status_callback=None, stop_callback=None):
        """
        Controla o loop de rastreamento periódico dos valores de EXP e Gold.
        - log_callback: função chamada para adicionar um novo log de texto na interface.
        - status_callback: função chamada para atualizar o tempo restante / status.
        - stop_callback: função chamada quando o tracker encerra (manualmente ou por limite de 1h).
        """
        self.log_callback = log_callback
        self.status_callback = status_callback
        self.stop_callback = stop_callback
        
        self.running = False
        self.thread = None
        
        # Configurações de Captura
        self.exp_coords = None
        self.gold_coords = None
        self.nivel = "Normal"
        self.fase = "Fase 2"
        self.ato = "Ato 1"
        self.composicao = []  # Lista de strings (ex: ["Knight", "Sorcerer"])
        
        # Histórico estruturado para Excel
        self.logs_history = []
        
        # Controle de Tempo
        self.start_time = None
        self.max_duration = 3600  # 1 hora em segundos
        self.check_interval = 5   # Verifica a cada 5 segundos

    def update_config(self, exp_coords, gold_coords, nivel, fase, ato, composicao):
        """Atualiza os parâmetros de rastreamento em tempo real."""
        self.exp_coords = exp_coords
        self.gold_coords = gold_coords
        self.nivel = nivel
        self.fase = fase
        self.ato = ato
        self.composicao = composicao

    def start(self):
        if self.running:
            return
        
        self.running = True
        self.start_time = time.time()
        self.logs_history = []
        self.start_exp = None
        self.start_gold = None
        
        # Inicia a thread de monitoramento
        self.thread = threading.Thread(target=self._run_loop, daemon=True)
        self.thread.start()
        
        if self.status_callback:
            self.status_callback("Iniciado")

    def stop(self):
        if not self.running:
            return
        
        self.running = False
        if self.status_callback:
            self.status_callback("Parado")
        if self.stop_callback:
            self.stop_callback()

    def _run_loop(self):
        while self.running:
            elapsed = time.time() - self.start_time
            
            # Limite de 1 hora
            if elapsed >= self.max_duration:
                if self.log_callback:
                    self.log_callback("--- Tempo limite de 1 hora atingido. Monitoramento finalizado. ---")
                self.running = False
                break
                
            # Executa captura e OCR
            exp_val = read_numeric_region(self.exp_coords, "exp")
            gold_val = read_numeric_region(self.gold_coords, "gold")
            
            # Inicializa bases no primeiro valor válido lido
            if self.start_exp is None and exp_val is not None:
                self.start_exp = exp_val
            if self.start_gold is None and gold_val is not None:
                self.start_gold = gold_val
                
            # Calcula taxas por hora
            exp_gained = exp_val - self.start_exp if (self.start_exp is not None and exp_val is not None) else 0
            gold_gained = gold_val - self.start_gold if (self.start_gold is not None and gold_val is not None) else 0
            
            elapsed_hours = elapsed / 3600.0
            exp_ph = int(exp_gained / elapsed_hours) if elapsed_hours > 0.001 else 0
            gold_ph = int(gold_gained / elapsed_hours) if elapsed_hours > 0.001 else 0
            
            # Formata timestamp
            now = datetime.datetime.now()
            time_str = now.strftime("%H:%M:%S")
            date_str = now.strftime("%d/%m/%Y")
            
            # Constrói string de composição ativa
            comp_str = ", ".join([c.upper() for c in self.composicao]) if self.composicao else "NENHUM"
            
            # Formata valores para exibição bonita
            exp_display = f"{exp_val:,}".replace(",", ".") if exp_val is not None else "---"
            gold_display = f"{gold_val:,}".replace(",", ".") if gold_val is not None else "---"
            
            # Mensagem de log (inclui ATO)
            log_line = f"{time_str} {date_str} : XP {exp_display} | GOLD {gold_display} | COMP ATIVA: {comp_str} - {self.nivel.upper()} {self.fase.upper()} {self.ato.upper()}"
            
            # Salva histórico
            self.logs_history.append({
                "timestamp": f"{date_str} {time_str}",
                "tempo_decorrido": "",
                "exp": exp_val,
                "exp_ph": exp_ph,
                "gold": gold_val,
                "gold_ph": gold_ph,
                "nivel": self.nivel,
                "fase": self.fase,
                "ato": self.ato,
                "composicao": comp_str
            })
            
            if self.log_callback:
                self.log_callback(log_line)
                
            # Atualiza status de tempo decorrido
            el_min = int(elapsed // 60)
            el_sec = int(elapsed % 60)
            if self.status_callback:
                self.status_callback(f"Ativo - Tempo Decorrido: {el_min:02d}:{el_sec:02d}")
                
            # Sleep com verificações curtas para parar rápido quando solicitado
            for _ in range(self.check_interval):
                if not self.running:
                    break
                time.sleep(1)
                
        # Encerramento final: grava tempo decorrido final no último registro
        final_elapsed = time.time() - self.start_time
        final_min = int(final_elapsed // 60)
        final_sec = int(final_elapsed % 60)
        final_time_str = f"{final_min:02d}:{final_sec:02d}"
        
        if self.logs_history:
            self.logs_history[-1]["tempo_decorrido"] = final_time_str
            
        self.running = False
        if self.stop_callback:
            self.stop_callback()
