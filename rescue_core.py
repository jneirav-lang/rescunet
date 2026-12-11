from collections import deque
from functools import lru_cache
from heapq import heappush, heappop
from time import perf_counter


class RoadNetwork:
    """Grafo vial con listas de adyacencia y pesos expresados en minutos."""

    def __init__(self):
        self.adjacency = {}

    def add_node(self, node):
        self.adjacency.setdefault(node, [])

    def add_edge(self, source, target, weight, bidirectional=True):
        # Cada vecino guarda el tiempo de viaje usado como peso por Dijkstra.
        self.add_node(source)
        self.add_node(target)
        self.adjacency[source].append((target, weight))
        if bidirectional:
            self.adjacency[target].append((source, weight))

    def remove_edge(self, source, target):
        self.adjacency[source] = [(n, w) for n, w in self.adjacency.get(source, []) if n != target]
        self.adjacency[target] = [(n, w) for n, w in self.adjacency.get(target, []) if n != source]

    def bfs(self, start, max_levels=None):
        # FIFO garantiza visitar primero los nodos a menor número de tramos.
        visited = {start}
        queue = deque([(start, 0)])
        levels = {start: 0}
        order = []
        while queue:
            node, level = queue.popleft()
            order.append(node)
            if max_levels is not None and level >= max_levels:
                continue
            for neighbor, _ in self.adjacency.get(node, []):
                if neighbor not in visited:
                    visited.add(neighbor)
                    levels[neighbor] = level + 1
                    queue.append((neighbor, level + 1))
        return order, levels

    def dfs(self, start):
        # La pila explícita evita depender de la profundidad de recursión de Python.
        visited = set()
        order = []
        stack = [start]
        while stack:
            node = stack.pop()
            if node in visited:
                continue
            visited.add(node)
            order.append(node)
            for neighbor, _ in reversed(self.adjacency.get(node, [])):
                if neighbor not in visited:
                    stack.append(neighbor)
        return order

    def dijkstra(self, start, end=None):
        # Se ignoran entradas antiguas del heap cuando ya existe una distancia mejor.
        distances = {start: 0}
        previous = {}
        heap = [(0, start)]
        while heap:
            distance, node = heappop(heap)
            if distance != distances[node]:
                continue
            if node == end:
                break
            for neighbor, weight in self.adjacency.get(node, []):
                candidate = distance + weight
                if candidate < distances.get(neighbor, float("inf")):
                    distances[neighbor] = candidate
                    previous[neighbor] = node
                    heappush(heap, (candidate, neighbor))
        if end is not None and end not in distances:
            return float("inf"), []
        if end is None:
            return distances, previous
        # Reconstruye el camino desde el destino siguiendo sus predecesores.
        path = []
        node = end
        while node != start:
            path.append(node)
            node = previous[node]
        path.append(start)
        path.reverse()
        return distances[end], path


class EmergencySystem:
    """Reglas de despacho y asignación hospitalaria sobre una red vial."""

    def __init__(self, network):
        self.network = network
        self.units = []
        self.hospitals = []

    def add_unit(self, unit_id, location, equipment, available=True):
        self.units.append({
            "id": unit_id,
            "location": location,
            "equipment": set(equipment),
            "available": available,
        })

    def add_hospital(self, hospital_id, location, uci_beds, specialties):
        self.hospitals.append({
            "id": hospital_id,
            "location": location,
            "uci_beds": uci_beds,
            "specialties": set(specialties),
        })

    def greedy_assign_unit(self, incident, required_equipment):
        required = set(required_equipment)
        choices = []
        for unit in self.units:
            # El filtrado evita despachar unidades ocupadas o sin el equipo pedido.
            if not unit["available"] or not required.issubset(unit["equipment"]):
                continue
            eta, _ = self.network.dijkstra(unit["location"], incident)
            if eta != float("inf"):
                choices.append((eta, unit["id"], unit))
        return min(choices, default=None)

    def select_hospital_dp(self, incident, patient_severity, required_specialty):
        patient = {
            "id": "incidente",
            "location": incident,
            "severity": patient_severity,
            "specialty": required_specialty,
        }
        assignments = self.allocate_patients_dp([patient])
        return assignments[0]["hospital"] if assignments else None

    def allocate_patients_dp(self, patients):
        """Minimiza ETA ponderado por triage respetando camas y especialidades."""
        hospitals = [hospital for hospital in self.hospitals if hospital["uci_beds"] > 0]
        if not patients or not hospitals:
            return []

        severity_weight = {"Rojo": 3, "Amarillo": 2, "Verde": 1}
        # Se calculan las rutas una sola vez antes de explorar estados de asignación.
        travel_times = []
        for patient in patients:
            row = []
            for hospital in hospitals:
                if patient["specialty"] not in hospital["specialties"]:
                    row.append(float("inf"))
                    continue
                eta, _ = self.network.dijkstra(patient["location"], hospital["location"])
                row.append(eta)
            travel_times.append(row)

        @lru_cache(maxsize=None)
        def solve(patient_index, remaining_beds):
            # Estado: paciente actual y camas libres por hospital.
            # El caso base asigna a todos; cada transición consume una cama.
            if patient_index == len(patients):
                return 0, ()

            patient = patients[patient_index]
            weight = severity_weight.get(patient["severity"], 1)
            best = None
            for hospital_index, hospital in enumerate(hospitals):
                eta = travel_times[patient_index][hospital_index]
                if remaining_beds[hospital_index] == 0 or eta == float("inf"):
                    continue
                next_beds = list(remaining_beds)
                next_beds[hospital_index] -= 1
                following = solve(patient_index + 1, tuple(next_beds))
                if following is None:
                    continue
                # El triage rojo pesa más en el costo, por lo que prioriza ETA menores.
                cost = weight * eta + following[0]
                assignment = {
                    "patient": patient,
                    "hospital": hospital,
                    "eta": eta,
                }
                candidate = (cost, (assignment,) + following[1])
                if best is None or candidate[0] < best[0]:
                    best = candidate
            return best

        result = solve(
            0,
            tuple(hospital["uci_beds"] for hospital in hospitals),
        )
        return list(result[1]) if result is not None else []


def benchmark(graph_sizes=(100, 500, 1000), repetitions=3):
    """Mide el promedio de BFS, DFS y Dijkstra en grafos sintéticos conectados."""
    results = []
    for size in graph_sizes:
        network = RoadNetwork()
        # Cadena más conexiones cada diez nodos: mantiene el grafo conectado y crece
        # de forma reproducible para comparar tamaños de entrada.
        for node in range(size):
            network.add_node(node)
            if node:
                network.add_edge(node - 1, node, 1.0)
            if node < size - 10:
                network.add_edge(node, node + 10, 2.0)
        start = 0
        end = size - 1

        bfs_times = []
        dfs_times = []
        dijkstra_times = []
        for _ in range(repetitions):
            # perf_counter ofrece resolución adecuada para mediciones breves.
            t = perf_counter()
            network.bfs(start)
            bfs_times.append((perf_counter() - t) * 1000)

            t = perf_counter()
            network.dfs(start)
            dfs_times.append((perf_counter() - t) * 1000)

            t = perf_counter()
            network.dijkstra(start, end)
            dijkstra_times.append((perf_counter() - t) * 1000)

        results.append({
            "nodes": size,
            "edges": sum(len(neighbors) for neighbors in network.adjacency.values()) // 2,
            "bfs_ms": sum(bfs_times) / repetitions,
            "dfs_ms": sum(dfs_times) / repetitions,
            "dijkstra_ms": sum(dijkstra_times) / repetitions,
        })
    return results
