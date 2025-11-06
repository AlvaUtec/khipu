import os

# 1. Create C++ file (Sequential)
# This is a modified version of the user's file:
# - Takes N as a command-line argument
# - Uses 'double' to prevent overflow and get more realistic timings
# - Uses 'omp_get_wtime()' for consistent high-resolution timing
# - Prints only the time for easy parsing
matriz_vector_sec_code = """
#include <iostream>
#include <vector>
#include <stdio.h>
#include <stdlib.h>
#include <omp.h> // For omp_get_wtime()

int main(int argc, char *argv[]) {
    if (argc != 2) {
        printf("Usage: %s <N>\\n", argv[0]);
        return 1;
    }
    
    int N = atoi(argv[1]);
    if (N <= 0) {
        printf("N must be a positive integer\\n");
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
    printf("%.8f\\n", elapsed);

    // Clean up
    delete[] A;
    delete[] v;
    delete[] x;

    return 0;
}
"""
with open("matriz-vector_sec.cpp", "w") as f:
    f.write(matriz_vector_sec_code)

# 2. Create C++ file (OpenMP)
matriz_vector_omp_code = """
#include <iostream>
#include <vector>
#include <stdio.h>
#include <stdlib.h>
#include <omp.h>

int main(int argc, char *argv[]) {
    if (argc != 2) {
        printf("Usage: %s <N>\\n", argv[0]);
        return 1;
    }
    
    int N = atoi(argv[1]);
    if (N <= 0) {
        printf("N must be a positive integer\\n");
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

    printf("%.8f\\n", elapsed);

    delete[] A;
    delete[] v;
    delete[] x;

    return 0;
}
"""
with open("matriz-vector_omp.cpp", "w") as f:
    f.write(matriz_vector_omp_code)

# 3. Create C++ file (MPI)
matriz_vector_mpi_code = """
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
        if (rank == 0) printf("Usage: %s <N>\\n", argv[0]);
        MPI_Finalize();
        return 1;
    }

    int N = atoi(argv[1]);
    if (N <= 0) {
        if (rank == 0) printf("N must be a positive integer\\n");
        MPI_Finalize();
        return 1;
    }

    if (N % size != 0) {
        if (rank == 0) printf("N must be divisible by the number of processes\\n");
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
        printf("%.8f\\n", elapsed);
        delete[] A;
        delete[] x;
    }

    delete[] v;
    delete[] local_A;
    delete[] local_x;

    MPI_Finalize();
    return 0;
}
"""
with open("matriz-vector_mpi.cpp", "w") as f:
    f.write(matriz_vector_mpi_code)

# 4. Create C++ file (Hybrid MPI + OpenMP)
matriz_vector_hybrid_code = """
#include <mpi.h>
#include <omp.h>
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
        if (rank == 0) printf("Usage: %s <N>\\n", argv[0]);
        MPI_Finalize();
        return 1;
    }

    int N = atoi(argv[1]);
    if (N <= 0) {
        if (rank == 0) printf("N must be a positive integer\\n");
        MPI_Finalize();
        return 1;
    }

    if (N % size != 0) {
        if (rank == 0) printf("N must be divisible by the number of processes\\n");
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
        // Initialize (can be parallelized too)
        for (int i = 0; i < N; i++) {
            for (int j = 0; j < N; j++)
                A[i * N + j] = 1.5;
            v[i] = 2.0;
        }
    }

    double start, end;
    if (rank == 0) start = MPI_Wtime();

    MPI_Bcast(v, N, MPI_DOUBLE, 0, MPI_COMM_WORLD);

    MPI_Scatter(A, local_N * N, MPI_DOUBLE,
                local_A, local_N * N, MPI_DOUBLE,
                0, MPI_COMM_WORLD);

    // Each process uses OpenMP to compute its part
    #pragma omp parallel for
    for (int i = 0; i < local_N; i++) {
        local_x[i] = 0.0;
        for (int j = 0; j < N; j++) {
            local_x[i] += local_A[i * N + j] * v[j];
        }
    }

    MPI_Gather(local_x, local_N, MPI_DOUBLE,
               x, local_N, MPI_DOUBLE,
               0, MPI_COMM_WORLD);

    if (rank == 0) {
        end = MPI_Wtime();
        double elapsed = end - start;
        printf("%.8f\\n", elapsed);
        delete[] A;
        delete[] x;
    }

    delete[] v;
    delete[] local_A;
    delete[] local_x;

    MPI_Finalize();
    return 0;
}
"""
with open("matriz-vector_hybrid.cpp", "w") as f:
    f.write(matriz_vector_hybrid_code)

# 5. Create Python plotting script
plot_results_py_code = """
import matplotlib.pyplot as plt
import numpy as np
import os

# --- 3.1) MPI Plot ---
np_mpi = [2, 4, 8, 16]
times_mpi = []
try:
    with open('mpi_times.txt', 'r') as f:
        times_mpi = [float(line.strip()) for line in f.readlines()]

    if len(times_mpi) == len(np_mpi):
        plt.figure(figsize=(10, 6))
        plt.plot(np_mpi, times_mpi, 'o-', label='MPI')
        plt.title('Tiempo de Ejecución vs. Número de Procesos MPI (3.1)')
        plt.xlabel('Número de Procesos (np)')
        plt.ylabel('Tiempo (segundos)')
        plt.xticks(np_mpi)
        plt.grid(True)
        plt.legend()
        plt.savefig('mpi_time.png')
        print("Generated mpi_time.png")
    else:
        print("Error: mpi_times.txt does not have the expected number of lines (4).")

except FileNotFoundError:
    print("Warning: mpi_times.txt not found. Skipping plot 3.1.")
except Exception as e:
    print(f"Error processing mpi_times.txt: {e}")

# --- 3.2) OMP Plot ---
nthreads_omp = [2, 4, 8, 16]
times_omp = []
try:
    with open('omp_times.txt', 'r') as f:
        times_omp = [float(line.strip()) for line in f.readlines()]

    if len(times_omp) == len(nthreads_omp):
        plt.figure(figsize=(10, 6))
        plt.plot(nthreads_omp, times_omp, 's-', label='OpenMP', color='green')
        plt.title('Tiempo de Ejecución vs. Número de Threads OMP (3.2)')
        plt.xlabel('Número de Threads (nthreads)')
        plt.ylabel('Tiempo (segundos)')
        plt.xticks(nthreads_omp)
        plt.grid(True)
        plt.legend()
        plt.savefig('omp_time.png')
        print("Generated omp_time.png")
    else:
        print("Error: omp_times.txt does not have the expected number of lines (4).")
        
except FileNotFoundError:
    print("Warning: omp_times.txt not found. Skipping plot 3.2.")
except Exception as e:
    print(f"Error processing omp_times.txt: {e}")


# --- 3.3) Hybrid Speedup Plot ---
try:
    with open('sequential_time.txt', 'r') as f:
        t_base = float(f.readline().strip())

    np_hybrid = [2, 4, 8, 16]
    nthreads_hybrid = [2, 4, 6]
    
    plt.figure(figsize=(12, 8))
    
    # Plot MPI Speedup first for comparison
    if times_mpi: # Use data from 3.1 if available
        speedup_mpi = [t_base / t for t in times_mpi]
        plt.plot(np_mpi, speedup_mpi, 'o--', label='MPI Puro (Speedup)')
    
    # Plot Hybrid Speedup
    all_hybrid_found = True
    for nt in nthreads_hybrid:
        hybrid_file = f'hybrid_times_{nt}.txt'
        times_hybrid = []
        try:
            with open(hybrid_file, 'r') as f:
                times_hybrid = [float(line.strip()) for line in f.readlines()]
            
            if len(times_hybrid) == len(np_hybrid):
                speedup_hybrid = [t_base / t for t in times_hybrid]
                plt.plot(np_hybrid, speedup_hybrid, '^-', label=f'Hybrid (nt={nt}) Speedup')
            else:
                print(f"Warning: {hybrid_file} does not have the expected number of lines (4). Skipping.")
                all_hybrid_found = False
        
        except FileNotFoundError:
            print(f"Warning: {hybrid_file} not found. Skipping.")
            all_hybrid_found = False
    
    if all_hybrid_found or times_mpi:
        plt.title('Velocidad (Speedup) vs. Número de Procesos (3.3)')
        plt.xlabel('Número de Procesos (np)')
        plt.ylabel('Velocidad (Speedup = T_secuencial / T_paralelo)')
        plt.xticks(np_hybrid)
        plt.legend()
        plt.grid(True)
        plt.savefig('hybrid_speedup.png')
        print("Generated hybrid_speedup.png")
    else:
        print("Skipping plot 3.3 due to missing data.")

except FileNotFoundError:
    print("Warning: sequential_time.txt not found. Cannot calculate speedup for plot 3.3.")
except Exception as e:
    print(f"An error occurred during plot 3.3: {e}")
"""
with open("plot_results.py", "w") as f:
    f.write(plot_results_py_code)

# 6. Create README.md for question 3.4
readme_code = """
# 3.4) Discusión de Escalabilidad y Modelo Híbrido

## Escalabilidad de los Resultados

La escalabilidad de un algoritmo paralelo mide cómo mejora el rendimiento (generalmente en tiempo de ejecución o velocidad/speedup) a medida que se añaden más recursos de cómputo (procesos o threads).

* **OpenMP (Escalabilidad Fuerte):** Para este problema, que es "vergonzosamente paralelo" por filas, se espera una escalabilidad casi lineal en un solo nodo, hasta que se satura un recurso. El principal cuello de botella no será la computación, sino el **ancho de banda de la memoria**. El cálculo `x[i] += A[i*N+j] * v[j]` requiere leer muchos datos (`A[i*N+j]` y `v[j]`) para realizar una sola operación de suma-multiplicación. Eventualmente, añadir más threads no acelerará el programa porque la memoria ya estará operando a su máxima capacidad.

* **MPI (Escalabilidad Fuerte):** La escalabilidad de MPI también debería ser buena. El problema se descompone limpiamente. Las principales comunicaciones son `MPI_Bcast` (del vector `v`), `MPI_Scatter` (de la matriz `A`) y `MPI_Gather` (del resultado `x`). El cómputo (`O(N^2 / np)`) debería dominar la comunicación (`O(N*log(np) + N^2/np)`) mientras `N` sea grande. Es un problema con un ratio cómputo/comunicación favorable.

## Utilidad del Modelo Híbrido (MPI+OMP)

El modelo híbrido combina la paralelización entre nodos (con MPI) y dentro de un nodo (con OpenMP).

**¿Es útil para este problema? Sí, es la solución más práctica para un clúster real.**

1.  **Entorno de Clúster (Multi-Nodo):** Este es el escenario donde el modelo híbrido brilla. Supongamos que tenemos un clúster de 8 nodos, y cada nodo tiene 16 núcleos.
    * **MPI Puro:** Podríamos lanzar `8 * 16 = 128` procesos MPI. Esto crearía una gran sobrecarga de comunicación, ya que los 16 procesos en el mismo nodo competirían por el ancho de banda de la red y no compartirían datos eficientemente.
    * **Modelo Híbrido:** La estrategia óptima sería lanzar **un proceso MPI por nodo** (8 procesos MPI en total) y que cada proceso MPI use **16 threads OpenMP** para usar todos los núcleos del nodo.

2.  **Beneficios del Modelo Híbrido:**
    * **Reducción de la Comunicación:** Al haber menos procesos MPI, la sobrecarga de comunicación de red (la parte más lenta) se reduce drásticamente.
    * **Eficiencia de Memoria:** Los 16 threads OpenMP *dentro* de un nodo comparten la misma memoria, lo que significa que el vector `v` y el bloque `local_A` de la matriz solo necesitan estar en la memoria de ese nodo una vez, siendo accesibles para todos los threads.
    * **Balanceo de Carga:** Permite un balanceo de carga flexible, adaptándose a la arquitectura jerárquica (nodos, sockets, núcleos) del hardware moderno.

**Conclusión:**
Para un solo PC, OpenMP puro es probablemente la solución más simple y rápida. Pero para resolver problemas a gran escala en un clúster (HPC), el **modelo híbrido es la arquitectura estándar y más eficiente** para problemas como la multiplicación matriz-vector, ya que optimiza el uso de recursos tanto *dentro* como *entre* los nodos.
"""
with open("README.md", "w") as f:
    f.write(readme_code)

# 7. Create the shell script to run everything
run_all_sh_code = """
#!/bin/bash

# --- Configuración ---
# N debe ser grande para ver diferencias y divisible por 2, 4, 8, 16
N=8192
NP_LIST="2 4 8 16"
NT_LIST="2 4 8 16"
NP_HYBRID_LIST="2 4 8 16"
NT_HYBRID_LIST="2 4 6"

echo "Compilando programas C++..."

# Compilar Secuencial
g++ -o matriz_vector_sec matriz-vector_sec.cpp -O3 -fopenmp # -fopenmp por omp_get_wtime

# Compilar OMP
g++ -o matriz_vector_omp matriz-vector_omp.cpp -O3 -fopenmp

# Compilar MPI
# Es importante usar el wrapper 'mpic++'
mpic++ -o matriz_vector_mpi matriz-vector_mpi.cpp -O3

# Compilar Hybrid
# Usar 'mpic++' y añadir '-fopenmp'
mpic++ -o matriz_vector_hybrid matriz-vector_hybrid.cpp -O3 -fopenmp

echo "Compilación completada."
echo "---------------------------------"
echo "N (Tamaño de matriz) = $N"
echo "---------------------------------"

# --- 1. Ejecutar Secuencial (para Speedup) ---
echo "Ejecutando Secuencial..."
./matriz_vector_sec $N > sequential_time.txt
T_SEQ=$(cat sequential_time.txt)
echo "Tiempo Secuencial: $T_SEQ segundos"


# --- 2. Ejecutar MPI (Pregunta 3.1) ---
echo "Ejecutando MPI..."
rm -f mpi_times.txt
for np in $NP_LIST; do
    echo "  MPI - np=$np"
    mpirun -np $np ./matriz_vector_mpi $N >> mpi_times.txt
done
echo "Tiempos MPI guardados en mpi_times.txt"


# --- 3. Ejecutar OMP (Pregunta 3.2) ---
echo "Ejecutando OpenMP..."
rm -f omp_times.txt
for nt in $NT_LIST; do
    echo "  OMP - nthreads=$nt"
    OMP_NUM_THREADS=$nt ./matriz_vector_omp $N >> omp_times.txt
done
echo "Tiempos OMP guardados en omp_times.txt"


# --- 4. Ejecutar Hybrid (Pregunta 3.3) ---
echo "Ejecutando Hybrid (MPI+OMP)..."
for nt in $NT_HYBRID_LIST; do
    rm -f "hybrid_times_${nt}.txt"
    echo "  Hybrid - nthreads=$nt"
    for np in $NP_HYBRID_LIST; do
        echo "    np=$np, nthreads=$nt"
        OMP_NUM_THREADS=$nt mpirun -np $np ./matriz_vector_hybrid $N >> "hybrid_times_${nt}.txt"
    done
    echo "Tiempos guardados en hybrid_times_${nt}.txt"
done


# --- 5. Generar Gráficas ---
echo "Generando gráficas con Python..."
python3 plot_results.py

echo "---------------------------------"
echo "¡Ejecución completada!"
echo "Archivos generados:"
echo "- Gráficas: mpi_time.png, omp_time.png, hybrid_speedup.png"
echo "- Discusión: README.md"
echo "- Datos de tiempo: sequential_time.txt, mpi_times.txt, omp_times.txt, hybrid_times_*.txt"
echo "- Binarios: matriz_vector_sec, matriz_vector_omp, matriz_vector_mpi, matriz_vector_hybrid"
echo "- Código C++: matriz-vector_sec.cpp, matriz-vector_omp.cpp, matriz-vector_mpi.cpp, matriz-vector_hybrid.cpp"
echo "- Script Python: plot_results.py"
echo "- Este script: run_all.sh"
"""
# Make the script executable
with open("run_all.sh", "w") as f:
    f.write(run_all_sh_code)

os.chmod("run_all.sh", 0o755)

print("Se han generado todos los archivos necesarios.")
print("Por favor, ejecute el script 'run_all.sh' en un entorno con 'g++', 'mpic++', 'mpirun', y 'python3' (con 'matplotlib') instalados.")
print("\nArchivos creados:")
print("- matriz-vector_sec.cpp (Secuencial con 'double' y N por argumento)")
print("- matriz-vector_omp.cpp (OpenMP)")
print("- matriz-vector_mpi.cpp (MPI)")
print("- matriz-vector_hybrid.cpp (MPI + OpenMP)")
print("- plot_results.py (Script de Python para gráficas)")
print("- README.md (Discusión de la pregunta 3.4)")
print("- run_all.sh (Script ejecutable para compilar y correr todo)")
