# RescueNet

Prototipo académico de despacho de emergencias y cálculo de rutas en una red vial
representada mediante un grafo ponderado. La interfaz de escritorio está hecha con
Tkinter y el código funcional usa únicamente la biblioteca estándar de Python.

## Requisitos

- Python 3.10 o posterior.
- Tkinter habilitado (incluido en la instalación oficial de Python para Windows).
- No se requieren paquetes externos.

## Ejecución

Desde la carpeta del proyecto:

```powershell
python app.py
```

Para ejecutar las pruebas:

```powershell
python -m unittest -v
```

En Windows también se puede ejecutar `run_rescuenet.bat`.

## Uso de la demostración

La aplicación inicia con una red pequeña de ejemplo. En “Nueva emergencia” se
indican el nodo del incidente, el triage (`Rojo`, `Amarillo` o `Verde`) y el
equipamiento requerido (por ejemplo, `UCI` o `BLS`). “Asignar unidad y ruta”
selecciona una unidad libre y calcula rutas al incidente y al hospital. Para
simular un cierre, se introducen dos nodos conectados y se pulsa “Bloquear vía y
reenrutar”. El botón de pruebas mide BFS, DFS y Dijkstra en grafos de tres tamaños.

Los pesos de las aristas representan minutos de viaje de ejemplo, no mediciones
GPS ni datos de tráfico reales. Las unidades, hospitales, disponibilidad y
capacidades se cargan como datos de demostración en `app.py`.

## Algoritmos y estructuras

- **BFS:** explora los nodos por niveles para estimar cobertura por cantidad de
  tramos. Complejidad: `O(V + E)`.
- **DFS:** recorre los nodos alcanzables para inspeccionar conectividad.
  Complejidad: `O(V + E)`.
- **Dijkstra:** calcula rutas de menor tiempo con pesos no negativos y una cola de
  prioridad. Complejidad con heap: `O((V + E) log V)`.
- **Greedy:** despacha la unidad libre y equipada con menor ETA estimado.
- **Programación dinámica:** asigna un conjunto de pacientes a hospitales con
  camas y especialidades disponibles, minimizando la suma del ETA ponderada por
  triage. Su estado registra el paciente y las camas restantes en cada hospital;
  el número de estados está acotado por `P * producto(camas_h + 1)`.

El grafo se almacena como listas de adyacencia (`dict` de listas); la búsqueda de
rutas usa `heapq`, BFS una cola `deque` y la asignación dinámica memoización.

## Archivos

- `app.py`: interfaz gráfica y datos de demostración.
- `rescue_core.py`: red vial, algoritmos de búsqueda, despacho, hospitales y pruebas
  de rendimiento.
- `test_rescuenet.py`: pruebas automatizadas.
- `informe_tecnico.pdf`: documentación técnica y análisis experimental.
- `resultados_experimentales.csv`: tiempos medidos en los tamaños del experimento.
- `generate_report.py`: generador del informe PDF y de la tabla CSV.

## Alcance y limitaciones

Este es un prototipo local para demostrar algoritmos. No se conecta a mapas,
coordenadas GPS, tráfico en vivo, sistemas hospitalarios ni servicios de
notificación; no debe utilizarse para despachar emergencias reales. Las rutas y
los resultados experimentales dependen del grafo sintético y del equipo donde se
ejecuten.

Para regenerar el informe y la tabla, instalar primero la dependencia opcional
para documentación (`python -m pip install -r requirements-docs.txt`) y ejecutar
`python generate_report.py`. La aplicación y sus pruebas no necesitan ReportLab.
