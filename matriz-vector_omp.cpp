
#include <iostream>
#include <vector>
#include <stdio.h>
#include <stdlib.h>
#include <omp.h>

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

    double* A = new double[N * N];
    double* v = new double[N];
    double* x = new double[N];

    // Initialize arrays (in parallel)
    #pragma omp parallel for
    for (int i = 0; i < N; i++) {
        for (int j = 0; j < N; j++)
            A[i * N + j] = 1.5;
        v[i] = 2.0;
    }

    double start = omp_get_wtime();
    
    // Parallelize the outer loop
    #pragma omp parallel for
    for (int i = 0; i < N; i++) {
        x[i] = 0.0; // Each thread initializes its own x[i]
        for (int j = 0; j < N; j++) {
            x[i] += A[i * N + j] * v[j];
        }
    }
    
    double end = omp_get_wtime();
    double elapsed = end - start;

    printf("%.8f\n", elapsed);

    delete[] A;
    delete[] v;
    delete[] x;

    return 0;
}
