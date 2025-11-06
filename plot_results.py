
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
