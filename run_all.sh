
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
