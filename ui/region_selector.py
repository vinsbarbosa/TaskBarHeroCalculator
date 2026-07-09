import tkinter as tk

class RegionSelector:
    def __init__(self, parent, title="Selecione a Região"):
        self.top = tk.Toplevel(parent)
        self.top.title(title)
        
        # Configura como tela cheia e sem bordas
        self.top.attributes("-alpha", 0.3)  # Janela semi-transparente
        self.top.attributes("-fullscreen", True)
        self.top.config(cursor="cross")
        self.top.overrideredirect(True)
        
        # Garante que a janela fique sempre por cima das outras durante a seleção
        self.top.attributes("-topmost", True)
        
        self.canvas = tk.Canvas(self.top, cursor="cross", bg="black", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        
        self.start_x = None
        self.start_y = None
        self.rect_id = None
        self.coords = None
        
        # Binds de eventos do mouse
        self.canvas.bind("<ButtonPress-1>", self.on_button_press)
        self.canvas.bind("<B1-Motion>", self.on_move_press)
        self.canvas.bind("<ButtonRelease-1>", self.on_button_release)
        
        # Atalho ESC para cancelar
        self.top.bind("<Escape>", self.cancel_selection)
        
    def on_button_press(self, event):
        self.start_x = event.x
        self.start_y = event.y
        # Cria um retângulo vermelho tracejado
        self.rect_id = self.canvas.create_rectangle(
            self.start_x, self.start_y, self.start_x, self.start_y,
            outline="red", width=2, dash=(4, 4)
        )
        
    def on_move_press(self, event):
        cur_x, cur_y = event.x, event.y
        self.canvas.coords(self.rect_id, self.start_x, self.start_y, cur_x, cur_y)
        
    def on_button_release(self, event):
        end_x, end_y = event.x, event.y
        
        # Normaliza coordenadas (garante x1 < x2 e y1 < y2)
        x1 = min(self.start_x, end_x)
        y1 = min(self.start_y, end_y)
        x2 = max(self.start_x, end_x)
        y2 = max(self.start_y, end_y)
        
        w = x2 - x1
        h = y2 - y1
        
        # Apenas aceita se a área for válida (maior que 5x5 pixels)
        if w > 5 and h > 5:
            self.coords = (x1, y1, x2, y2)
            
        self.top.destroy()
        
    def cancel_selection(self, event=None):
        self.coords = None
        self.top.destroy()
        
    def get_region(self):
        # Bloqueia a execução da chamada até que a janela de seleção seja destruída
        self.top.wait_window()
        return self.coords

def select_screen_region(parent, title="Selecione a Região"):
    selector = RegionSelector(parent, title)
    return selector.get_region()

if __name__ == "__main__":
    # Teste de compatibilidade caso rodado como principal
    root = tk.Tk()
    root.geometry("200x200")
    btn = tk.Button(root, text="Selecionar", command=lambda: print(select_screen_region(root)))
    btn.pack(pady=50)
    root.mainloop()
