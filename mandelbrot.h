#ifndef MANDELBROT_H
#define MANDELBROT_H

typedef struct {
    unsigned char r;
    unsigned char g;
    unsigned char b;
} Pixel;

void calculate_mandelbrot(int width, int height, 
                         double xmin, double xmax, 
                         double ymin, double ymax, 
                         int max_iter, Pixel* output);

#endif