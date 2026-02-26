#include "mandelbrot.h"
#include <math.h>
#include <stdio.h>

void get_color(int iter, int max_iter, Pixel* pixel) {
    if (iter == max_iter) {
        // Pontos no conjunto são pretos
        pixel->r = 0;
        pixel->g = 0;
        pixel->b = 0;
        return;
    }
    
    double t = (double)iter / max_iter;
    
    pixel->r = (unsigned char)(9 * (1 - t) * t * t * t * 255);
    pixel->g = (unsigned char)(15 * (1 - t) * (1 - t) * t * t * 255);
    pixel->b = (unsigned char)(8.5 * (1 - t) * (1 - t) * (1 - t) * t * 255);
}

void calculate_mandelbrot(int width, int height, 
                         double xmin, double xmax, 
                         double ymin, double ymax, 
                         int max_iter, Pixel* output) {
    
    double x_step = (xmax - xmin) / width;
    double y_step = (ymax - ymin) / height;
    
    #pragma omp parallel for collapse(2)
    for (int y = 0; y < height; y++) {
        for (int x = 0; x < width; x++) {
            double c_real = xmin + x * x_step;
            double c_imag = ymin + y * y_step;
            
            double z_real = 0;
            double z_imag = 0;
            int iter = 0;
            
            while (iter < max_iter && (z_real * z_real + z_imag * z_imag) < 4.0) {
                double z_real_new = z_real * z_real - z_imag * z_imag + c_real;
                double z_imag_new = 2 * z_real * z_imag + c_imag;
                
                z_real = z_real_new;
                z_imag = z_imag_new;
                
                iter++;
            }
            
            get_color(iter, max_iter, &output[y * width + x]);
        }
    }
}