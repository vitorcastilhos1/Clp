# Compilador e flags
CC = gcc
CFLAGS = -O3 -fPIC -Wall -fopenmp
LDFLAGS = -shared -lm

# Nomes dos arquivos
TARGET_LIB = libmandelbrot.so
C_SOURCES = mandelbrot.c
C_HEADER = mandelbrot.h
PYTHON_SCRIPT = main.py

# Detecta sistema operacional
UNAME_S := $(shell uname -s)
ifeq ($(UNAME_S),Linux)
    PYTHON = python3
endif
ifeq ($(UNAME_S),Darwin)
    PYTHON = python3
    # No macOS, pode precisar ajustar para compilar biblioteca universal
    CFLAGS += -arch x86_64 -arch arm64
endif
ifeq ($(OS),Windows_NT)
    PYTHON = python
    TARGET_LIB = mandelbrot.dll
    LDFLAGS += -Wl,--out-implib,libmandelbrot.a
endif

# Regras principais
all: $(TARGET_LIB)

# Compila a biblioteca compartilhada
$(TARGET_LIB): $(C_SOURCES) $(C_HEADER)
	$(CC) $(CFLAGS) $(LDFLAGS) -o $(TARGET_LIB) $(C_SOURCES)

# Limpa arquivos compilados
clean:
	rm -f $(TARGET_LIB) *.o *.pyc *.png
	rm -rf __pycache__

# Executa o programa
run: $(TARGET_LIB)
	$(PYTHON) $(PYTHON_SCRIPT)

# Executa um caso de estudo (zoom em uma área específica)
case-study: $(TARGET_LIB)
	@echo "Executando caso de estudo: Zoom na Espiral de Mandelbrot"
	$(PYTHON) -c "import ctypes; lib = ctypes.CDLL('./$(TARGET_LIB)')\
		from main import Pixel;\
		import numpy as np;\
		from PIL import Image;\
		lib.calculate_mandelbrot.argtypes = [ctypes.c_int, ctypes.c_int, \
			ctypes.c_double, ctypes.c_double, ctypes.c_double, ctypes.c_double, \
			ctypes.c_int, ctypes.POINTER(Pixel)];\
		width, height = 1920, 1080;\
		pixels = (Pixel * (width * height))();\
		lib.calculate_mandelbrot(width, height, -0.74877, -0.74872, 0.06505, 0.06510, 500, pixels);\
		img = np.zeros((height, width, 3), dtype=np.uint8);\
		for i in range(height):\
			for j in range(width):\
				p = pixels[i * width + j];\
				img[i,j] = [p.r, p.g, p.b];\
		Image.fromarray(img).save('case_study.png');\
		print('Caso de estudo concluído! Imagem salva como case_study.png')"

# Instala dependências (Linux/macOS)
install-deps:
	@echo "Instalando dependências Python..."
	pip install numpy pillow
	@echo "Verificando OpenMP..."
	@if [ "$(UNAME_S)" = "Linux" ]; then \
		sudo apt-get install libomp-dev || true; \
	elif [ "$(UNAME_S)" = "Darwin" ]; then \
		brew install libomp || true; \
	fi

.PHONY: all clean run case-study install-deps