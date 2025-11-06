
#include <mpi.h>
#include <iostream>
#include <stdio.h>
#include <stdlib.h>
#include <vector>

int main(int argc, char *argv[]) {
    MPI_Init(&argc, &argv);

    int rank, size;
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);

    if (argc != 2) {
        if (rank == 0) printf("Usage: %s <N>\n", argv[0]);
        MPI_Finalize();
        return 1;
    }

    int N = atoi(argv[1]);
    if (N <= 0) {
        if (rank == 0) printf("N must be a positive integer\n");
        MPI_Finalize();
        return 1;
    }

    if (N % size != 0) {
        if (rank == 0) printf("N must be divisible by the number of processes\n");
        MPI_Finalize();
        return 1;
    }

    int local_N = N / size; // Rows per process
    double* v = new double[N];
    double* local_A = new double[local_N * N];
    double* local_x = new double[local_N];
    
    double* A = NULL;
    double* x = NULL;
    
    if (rank == 0) {
        A = new double[N * N];
        x = new double[N];
        // Initialize
        for (int i = 0; i < N; i++) {
            for (int j = 0; j < N; j++)
                A[i * N + j] = 1.5;
            v[i] = 2.0;
        }
    }

    double start, end;
    if (rank == 0) start = MPI_Wtime();

    // Broadcast the vector v to all processes
    MPI_Bcast(v, N, MPI_DOUBLE, 0, MPI_COMM_WORLD);

    // Scatter the matrix A by row blocks
    MPI_Scatter(A, local_N * N, MPI_DOUBLE,
                local_A, local_N * N, MPI_DOUBLE,
                0, MPI_COMM_WORLD);

    // Each process computes its part
    for (int i = 0; i < local_N; i++) {
        local_x[i] = 0.0;
        for (int j = 0; j < N; j++) {
            local_x[i] += local_A[i * N + j] * v[j];
        }
    }

    // Gather all local_x results back to x on root
    MPI_Gather(local_x, local_N, MPI_DOUBLE,
               x, local_N, MPI_DOUBLE,
               0, MPI_COMM_WORLD);

    if (rank == 0) {
        end = MPI_Wtime();
        double elapsed = end - start;
        printf("%.8f\n", elapsed);
        delete[] A;
        delete[] x;
    }

    delete[] v;
    delete[] local_A;
    delete[] local_x;

    MPI_Finalize();
    return 0;
}
