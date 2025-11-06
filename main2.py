import os

# 1. Create the updated 'run_all.sh' script to run tests up to 32
run_all_sh_code_32 = """
#!/bin/bash

# --- Configuración ---
# N debe ser grande y divisible por 2, 4, 8, 16, 32
N=8192
NP_LIST="2 4 8 16 32"
NT_LIST="2 4 8 16 32"
NP_HYBRID_LIST="2 4 8 16 32"
NT_HYBRID_LIST="2 4 6"

echo "Compilando programas C++..."
# No es necesario recompilar si ya están compilados, pero por si acaso
g++ -o matriz_vector_sec matriz-vector_sec.cpp -O3 -fopenmp
g++ -o matriz_vector_omp matriz-vector_omp.cpp -O3 -fopenmp
mpic++ -o matriz_vector_mpi matriz-vector_mpi.cpp -O3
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


# --- 2. Ejecutar MPI (Pregunta 3.1) -> 32 ---
echo "Ejecutando MPI..."
rm -f mpi_times.txt
for np in $NP_LIST; do
    echo "  MPI - np=$np"
    mpirun -np $np ./matriz_vector_mpi $N >> mpi_times.txt
done
echo "Tiempos MPI guardados en mpi_times.txt"


# --- 3. Ejecutar OMP (Pregunta 3.2) -> 32 ---
echo "Ejecutando OpenMP..."
rm -f omp_times.txt
for nt in $NT_LIST; do
    echo "  OMP - nthreads=$nt"
    OMP_NUM_THREADS=$nt ./matriz_vector_omp $N >> omp_times.txt
done
echo "Tiempos OMP guardados en omp_times.txt"


# --- 4. Ejecutar Hybrid (Pregunta 3.3) -> 32 ---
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
echo "Verifica: mpi_time.png, omp_time.png, hybrid_speedup.png"
"""
with open("run_all.sh", "w") as f:
    f.write(run_all_sh_code_32)

# Make the script executable
os.chmod("run_all.sh", 0o755)

# 2. Create the updated 'plot_results.py' script to plot up to 32
plot_results_py_code_32 = """
import matplotlib.pyplot as plt
import numpy as np
import os

# --- 3.1) MPI Plot ---
np_mpi = [2, 4, 8, 16, 32]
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
        print(f"Error: mpi_times.txt tiene {len(times_mpi)} líneas, se esperaban {len(np_mpi)}.")

except FileNotFoundError:
    print("Warning: mpi_times.txt not found. Skipping plot 3.1.")
except Exception as e:
    print(f"Error processing mpi_times.txt: {e}")

# --- 3.2) OMP Plot ---
nthreads_omp = [2, 4, 8, 16, 32]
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
        print(f"Error: omp_times.txt tiene {len(times_omp)} líneas, se esperaban {len(nthreads_omp)}.")
        
except FileNotFoundError:
    print("Warning: omp_times.txt not found. Skipping plot 3.2.")
except Exception as e:
    print(f"Error processing omp_times.txt: {e}")


# --- 3.3) Hybrid Speedup Plot ---
try:
    with open('sequential_time.txt', 'r') as f:
        t_base = float(f.readline().strip())

    np_hybrid = [2, 4, 8, 16, 32]
    nthreads_hybrid = [2, 4, 6]
    
    plt.figure(figsize=(12, 8))
    
    # Plot MPI Speedup first for comparison
    if times_mpi and len(times_mpi) == len(np_hybrid): # Use data from 3.1
        speedup_mpi = [t_base / t for t in times_mpi]
        plt.plot(np_hybrid, speedup_mpi, 'o--', label='MPI Puro (Speedup)')
    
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
                print(f"Warning: {hybrid_file} tiene {len(times_hybrid)} líneas, se esperaban {len(np_hybrid)}. Skipping.")
                all_hybrid_found = False
        
        except FileNotFoundError:
            print(f"Warning: {hybrid_file} not found. Skipping.")
            all_hybrid_found = False
    
    if all_hybrid_found or (times_mpi and len(times_mpi) == len(np_hybrid)):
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
    f.write(plot_results_py_code_32)

print("He sobrescrito 'run_all.sh' y 'plot_results.py' con las nuevas versiones que llegan hasta 32.")
print("¡Simplemente vuelve a ejecutar './run_all.sh'!")
