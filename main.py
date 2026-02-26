import tkinter as tk
from tkinter import ttk
import ctypes
import numpy as np
from PIL import Image, ImageTk
import threading
import time

# Carrega a biblioteca compartilhada
lib = ctypes.CDLL('./libmandelbrot.so')

# Define os tipos para a função C
class Pixel(ctypes.Structure):
    _fields_ = [("r", ctypes.c_ubyte),
                ("g", ctypes.c_ubyte),
                ("b", ctypes.c_ubyte)]

# Configura a função calculate_mandelbrot
lib.calculate_mandelbrot.argtypes = [
    ctypes.c_int, ctypes.c_int,  # width, height
    ctypes.c_double, ctypes.c_double,  # xmin, xmax
    ctypes.c_double, ctypes.c_double,  # ymin, ymax
    ctypes.c_int,  # max_iter
    ctypes.POINTER(Pixel)  # output array
]

class MandelbrotViewer:
    def __init__(self, root):
        self.root = root
        self.root.title("Visualizador do Fractal de Mandelbrot")
        
        # Parâmetros iniciais
        self.width = 800
        self.height = 600
        self.xmin = -2.5
        self.xmax = 1.5
        self.ymin = -1.5
        self.ymax = 1.5
        self.max_iter = 100
        self.zoom_factor = 0.5
        
        # Variáveis de controle
        self.is_calculating = False
        self.current_image = None
        
        self.setup_ui()
        self.calculate_fractal()
    
    def setup_ui(self):
        """Configura a interface do usuário"""
        
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Canvas para exibir o fractal
        self.canvas = tk.Canvas(main_frame, width=self.width, height=self.height, bg='white')
        self.canvas.grid(row=0, column=0, columnspan=4)
        
        # Bind para eventos do mouse (zoom)
        self.canvas.bind("<Button-1>", self.on_click)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        
        # Controles
        ttk.Label(main_frame, text="Iterações:").grid(row=1, column=0, sticky=tk.W)
        self.iter_var = tk.IntVar(value=self.max_iter)
        self.iter_scale = ttk.Scale(main_frame, from_=10, to=500, 
                                    variable=self.iter_var, orient=tk.HORIZONTAL,
                                    command=self.on_iter_change)
        self.iter_scale.grid(row=1, column=1, sticky=(tk.W, tk.E))
        
        ttk.Label(main_frame, text=f"{self.max_iter}").grid(row=1, column=2, sticky=tk.W)
        
        ttk.Button(main_frame, text="Resetar Zoom", 
                  command=self.reset_view).grid(row=1, column=3, padx=5)
        
        ttk.Button(main_frame, text="Salvar Imagem", 
                  command=self.save_image).grid(row=1, column=4, padx=5)
        
        # Status bar
        self.status_var = tk.StringVar(value="Pronto")
        ttk.Label(main_frame, textvariable=self.status_var).grid(row=2, column=0, columnspan=5)
        
        # Configura redimensionamento
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
    
    def calculate_fractal(self):
        """Inicia o cálculo do fractal em uma thread separada"""
        if self.is_calculating:
            return
        
        self.is_calculating = True
        self.status_var.set("Calculando...")
        
        # Inicia thread para cálculo
        thread = threading.Thread(target=self._calculate_thread)
        thread.daemon = True
        thread.start()
    
    def _calculate_thread(self):
        """Thread de cálculo que chama a função C"""
        try:
            # Cria array de pixels
            num_pixels = self.width * self.height
            pixel_array = (Pixel * num_pixels)()
            
            # Chama a função C
            start_time = time.time()
            lib.calculate_mandelbrot(
                self.width, self.height,
                self.xmin, self.xmax,
                self.ymin, self.ymax,
                self.max_iter,
                pixel_array
            )
            calc_time = time.time() - start_time
            
            # Converte para imagem PIL
            img_array = np.zeros((self.height, self.width, 3), dtype=np.uint8)
            for i in range(self.height):
                for j in range(self.width):
                    pixel = pixel_array[i * self.width + j]
                    img_array[i, j] = [pixel.r, pixel.g, pixel.b]
            
            self.current_image = Image.fromarray(img_array)
            
            # Atualiza a interface na thread principal
            self.root.after(0, self._update_display, calc_time)
            
        except Exception as e:
            self.root.after(0, self.status_var.set, f"Erro: {str(e)}")
        finally:
            self.is_calculating = False
    
    def _update_display(self, calc_time):
        """Atualiza o display com a nova imagem"""
        if self.current_image:
            self.photo = ImageTk.PhotoImage(self.current_image)
            self.canvas.delete("all")
            self.canvas.create_image(0, 0, image=self.photo, anchor=tk.NW)
            
            self.status_var.set(f"Pronto - Tempo de cálculo: {calc_time:.2f}s")
            self.root.update_idletasks()
    
    def on_click(self, event):
        """Inicia seleção de área para zoom"""
        self.start_x = event.x
        self.start_y = event.y
        self.rect = self.canvas.create_rectangle(
            self.start_x, self.start_y, 
            self.start_x, self.start_y, 
            outline='red', width=2
        )
    
    def on_drag(self, event):
        """Atualiza retângulo de seleção"""
        self.canvas.coords(self.rect, self.start_x, self.start_y, event.x, event.y)
    
    def on_release(self, event):
        """Aplica zoom na área selecionada"""
        self.canvas.delete(self.rect)
        
        x1 = min(self.start_x, event.x)
        y1 = min(self.start_y, event.y)
        x2 = max(self.start_x, event.x)
        y2 = max(self.start_y, event.y)
        
        # Garante tamanho mínimo
        if x2 - x1 < 10 or y2 - y1 < 10:
            return
        
        # Converte coordenadas da tela para coordenadas do fractal
        x_range = self.xmax - self.xmin
        y_range = self.ymax - self.ymin
        
        new_xmin = self.xmin + (x1 / self.width) * x_range
        new_xmax = self.xmin + (x2 / self.width) * x_range
        new_ymin = self.ymin + (y1 / self.height) * y_range
        new_ymax = self.ymin + (y2 / self.height) * y_range
        
        self.xmin, self.xmax = new_xmin, new_xmax
        self.ymin, self.ymax = new_ymin, new_ymax
        
        self.calculate_fractal()
    
    def on_iter_change(self, value):
        """Quando o número de iterações muda"""
        self.max_iter = int(float(value))
        # Atualiza label
        for child in self.root.winfo_children():
            if isinstance(child, ttk.Frame):
                for subchild in child.winfo_children():
                    if isinstance(subchild, ttk.Label) and subchild.grid_info()['row'] == 1 and subchild.grid_info()['column'] == 2:
                        subchild.config(text=str(self.max_iter))
        
        self.calculate_fractal()
    
    def reset_view(self):
        """Reset para a visualização inicial"""
        self.xmin, self.xmax = -2.5, 1.5
        self.ymin, self.ymax = -1.5, 1.5
        self.calculate_fractal()
    
    def save_image(self):
        """Salva a imagem atual"""
        if self.current_image:
            filename = f"mandelbrot_{int(time.time())}.png"
            self.current_image.save(filename)
            self.status_var.set(f"Imagem salva como {filename}")

if __name__ == "__main__":
    root = tk.Tk()
    app = MandelbrotViewer(root)
    root.mainloop()