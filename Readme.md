# Visualizador do Fractal de Mandelbrot com Python e C

Este projeto implementa um visualizador interativo do fractal de Mandelbrot, utilizando Python para a interface gráfica e C para os cálculos numéricos intensivos.

## Arquivos do Repositório

- `main.py` - Interface gráfica em Python (Tkinter)
- `mandelbrot.c` - Implementação dos cálculos em C
- `mandelbrot.h` - Header com as definições para C
- `Makefile` - Automação de compilação e execução

## Dependências

### Python
- Python 3.6 ou superior
- NumPy
- Pillow (PIL)
- Tkinter (geralmente incluso no Python)

### C
- GCC ou Clang
- OpenMP (para paralelização)

## Compilação

Para compilar a biblioteca compartilhada em C:

```bash
make clean
make