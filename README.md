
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
