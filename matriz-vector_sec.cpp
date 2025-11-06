
#include <iostream>
#include <vector>
#include <stdio.h>
#include <stdlib.h>
#include <omp.h> // For omp_get_wtime()

int main(int argc, char *argv[]) {
    if (argc != 2) {
        printf("Usage: %s <N>\n", argv[0]);
        return 1;
    }
    
    int N = atoi(argv[1]);
    if (N <= 0) {
        printf("N must be a positive integer\n");
        return 1;
    }

    // Allocate memory
    double* A = new double[N * N];
    double* v = new double[N];
    double* x = new double[N];

    // Initialize arrays
    for (int i = 0; i < N; i++) {
        for (int j = 0; j < N; j++)
            A[i * N + j] = 1.5;
        v[i] = 2.0;
    }

    double start = omp_get_wtime();
    
    for (int i = 0; i < N; i++) {
        x[i] = 0.0;
        for (int j = 0; j < N; j++) {
            x[i] += A[i * N + j] * v[j];
        }
    }
    
    double end = omp_get_wtime();
    double elapsed = end - start;

    // Print only the elapsed time
    printf("%.8f\n", elapsed);

    // Clean up
    delete[] A;
    delete[] v;
    delete[] x;

    return 0;
}
