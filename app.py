from tkinter import Tk, Frame, Label, Button, Entry, StringVar, ttk, messagebox
from rescue_core import RoadNetwork, EmergencySystem, benchmark


class RescueNetApp:
    def __init__(self, root):
        self.root = root
        self.root.title("RescueNet - Despacho y Ruteo Prioritario")
        self.root.geometry("980x650")
        self.root.configure(bg="#eef3f8")
        self.network = self.create_demo_network()
        self.system = EmergencySystem(self.network)
        self.add_demo_entities()
        self.build_ui()

    def create_demo_network(self):
        # Nodos y tiempos sintéticos para probar rutas; no son datos GPS reales.
        network = RoadNetwork()
        nodes = {
            "Base Norte": (100, 100),
            "Base Central": (400, 300),
            "Base Sur": (150, 520),
            "Incidente": (500, 180),
            "Hospital Central": (760, 250),
            "Hospital Norte": (650, 80),
            "A": (250, 180),
            "B": (350, 120),
            "C": (600, 190),
            "D": (300, 420),
            "E": (550, 400),
        }
        for node in nodes:
            network.add_node(node)
        edges = [
            ("Base Norte", "B", 4), ("B", "Incidente", 5),
            ("Base Central", "A", 3), ("A", "Incidente", 4),
            ("Base Central", "D", 5), ("D", "Base Sur", 4),
            ("Incidente", "C", 3), ("C", "Hospital Central", 6),
            ("C", "Hospital Norte", 5), ("B", "Hospital Norte", 7),
            ("Incidente", "Hospital Central", 8), ("E", "Hospital Central", 4),
            ("A", "D", 6), ("D", "E", 5), ("E", "Hospital Central", 4),
        ]
        for source, target, weight in edges:
            network.add_edge(source, target, weight)
        self.node_positions = nodes
        return network

    def add_demo_entities(self):
        # Flota y hospitales de ejemplo que permiten probar filtros y asignación.
        self.system.add_unit("AMB-01", "Base Norte", ["BLS", "UCI"], True)
        self.system.add_unit("AMB-02", "Base Central", ["BLS"], True)
        self.system.add_unit("AMB-03", "Base Sur", ["UCI", "Neonatal"], True)
        self.system.add_hospital("Hospital Norte", "Hospital Norte", 5, ["Neurologia", "Trauma"])
        self.system.add_hospital("Hospital Central", "Hospital Central", 2, ["UCI", "Trauma", "Cardiologia"])

    def build_ui(self):
        header = Frame(self.root, bg="#12355b", height=70)
        header.pack(fill="x")
        Label(header, text="RESCUENET", fg="white", bg="#12355b",
              font=("Segoe UI", 18, "bold")).pack(side="left", padx=20, pady=15)
        Label(header, text="Despacho inteligente de emergencias",
              fg="#bcd7ef", bg="#12355b", font=("Segoe UI", 10)).pack(side="left", pady=20)

        main = Frame(self.root, bg="#eef3f8")
        main.pack(fill="both", expand=True, padx=15, pady=15)

        left = Frame(main, bg="white", width=300)
        left.pack(side="left", fill="y", padx=(0, 12))
        left.pack_propagate(False)
        Label(left, text="Nueva emergencia", bg="white",
              font=("Segoe UI", 13, "bold"), fg="#12355b").pack(pady=(15, 10))

        self.incident_var = StringVar(value="Incidente")
        self.severity_var = StringVar(value="Rojo")
        self.equipment_var = StringVar(value="UCI")
        self.block_from_var = StringVar(value="B")
        self.block_to_var = StringVar(value="Incidente")
        self.last_dispatch = None

        self.field(left, "Punto del incidente", self.incident_var)
        self.field(left, "Triage", self.severity_var)
        self.field(left, "Equipamiento requerido", self.equipment_var)
        Label(left, text="Cierre de vía", bg="white",
              font=("Segoe UI", 10, "bold"), fg="#12355b").pack(anchor="w", padx=18, pady=(14, 2))
        self.field(left, "Desde", self.block_from_var)
        self.field(left, "Hacia", self.block_to_var)

        Button(left, text="Asignar unidad y ruta",
               command=self.run_dispatch, bg="#d35400", fg="white",
               font=("Segoe UI", 10, "bold"), relief="flat", pady=8).pack(fill="x", padx=18, pady=12)
        Button(left, text="Bloquear vía y reenrutar",
               command=self.block_and_reroute, bg="#7b2131", fg="white",
               font=("Segoe UI", 10, "bold"), relief="flat", pady=8).pack(fill="x", padx=18, pady=(0, 8))
        Button(left, text="Ejecutar pruebas (3 tamaños)",
               command=self.run_benchmarks, bg="#12355b", fg="white",
               font=("Segoe UI", 10, "bold"), relief="flat", pady=8).pack(fill="x", padx=18)

        right = Frame(main, bg="white")
        right.pack(side="left", fill="both", expand=True)
        Label(right, text="Panel de operación", bg="white",
              font=("Segoe UI", 13, "bold"), fg="#12355b").pack(anchor="w", padx=15, pady=10)

        self.canvas = ttk.Frame(right)
        self.canvas.pack(fill="both", expand=True, padx=15)
        self.map = ttk.Treeview(self.canvas, columns=("dato", "valor"), show="headings", height=12)
        self.map.heading("dato", text="Análisis")
        self.map.heading("valor", text="Resultado")
        self.map.column("dato", width=180)
        self.map.column("valor", width=440)
        self.map.pack(fill="both", expand=True)

    def field(self, parent, label, variable):
        Label(parent, text=label, bg="white", fg="#4a6078",
              font=("Segoe UI", 9)).pack(anchor="w", padx=18, pady=(8, 2))
        Entry(parent, textvariable=variable, relief="solid",
              font=("Segoe UI", 10)).pack(fill="x", padx=18, ipady=4)

    def clear_table(self):
        for item in self.map.get_children():
            self.map.delete(item)

    def run_dispatch(self):
        incident = self.incident_var.get().strip()
        severity = self.severity_var.get().strip()
        equipment = [x.strip() for x in self.equipment_var.get().split(",") if x.strip()]
        if incident not in self.node_positions:
            messagebox.showerror("Entrada inválida",
                                 "Use un nodo válido: Incidente, A, B, C, D, E, o una base.")
            return
        choice = self.system.greedy_assign_unit(incident, equipment)
        if choice is None:
            messagebox.showwarning("Sin unidad disponible",
                                   "No existe una unidad disponible con ese equipamiento.")
            return
        eta, unit_id, unit = choice
        # Reutiliza el mismo criterio de ruta mínima para mostrar el camino al usuario.
        _, route = self.network.dijkstra(unit["location"], incident)

        # La demo asigna un paciente; el núcleo también expone asignación de varios.
        hospital = self.system.select_hospital_dp(incident, severity, "UCI")
        if hospital:
            hospital_eta, hospital_route = self.network.dijkstra(incident, hospital["location"])
        else:
            hospital_eta, hospital_route = float("inf"), []

        bfs_order, bfs_levels = self.network.bfs(incident, max_levels=3)
        dfs_order = self.network.dfs(incident)

        self.clear_table()
        rows = [
            ("Unidad seleccionada (Greedy)", f"{unit_id} desde {unit['location']}"),
            ("ETA a la emergencia", f"{eta:.1f} minutos"),
            ("Ruta de unidad", " -> ".join(route)),
            ("Triage", severity),
            ("Hospital seleccionado (DP)", hospital["id"] if hospital else "No disponible"),
            ("ETA al hospital", f"{hospital_eta:.1f} minutos" if hospital else "Sin ruta"),
            ("Ruta al hospital", " -> ".join(hospital_route) if hospital_route else "Sin ruta"),
            ("Cobertura BFS (3 niveles)", f"{len(bfs_order)} nodos: {', '.join(bfs_order)}"),
            ("Conectividad DFS", f"{len(dfs_order)} nodos encontrados"),
        ]
        for dato, valor in rows:
            self.map.insert("", "end", values=(dato, valor))
        self.last_dispatch = (unit, hospital)

    def block_and_reroute(self):
        source = self.block_from_var.get().strip()
        target = self.block_to_var.get().strip()
        if source not in self.node_positions or target not in self.node_positions:
            messagebox.showerror("Entrada inválida", "Los nodos del cierre deben existir en la red.")
            return
        if not any(neighbor == target for neighbor, _ in self.network.adjacency.get(source, [])):
            messagebox.showwarning("Vía no encontrada", "No existe una vía entre los nodos indicados.")
            return

        # El cierre modifica el grafo y obliga a calcular las rutas sobre la red actual.
        self.network.remove_edge(source, target)
        if self.last_dispatch is None:
            self.run_dispatch()
            return

        unit, hospital = self.last_dispatch
        incident = self.incident_var.get().strip()
        eta, route = self.network.dijkstra(unit["location"], incident)
        hospital_eta = float("inf")
        hospital_route = []
        if hospital:
            hospital_eta, hospital_route = self.network.dijkstra(incident, hospital["location"])

        self.clear_table()
        rows = [
            ("Cierre aplicado", f"{source} <-> {target}"),
            ("Reenrutamiento unidad", " -> ".join(route) if route else "Sin ruta disponible"),
            ("Nuevo ETA a emergencia", f"{eta:.1f} minutos" if eta != float("inf") else "Sin ruta"),
            ("Ruta al hospital", " -> ".join(hospital_route) if hospital_route else "Sin ruta disponible"),
            ("Nuevo ETA al hospital", f"{hospital_eta:.1f} minutos" if hospital_eta != float("inf") else "Sin ruta"),
        ]
        for dato, valor in rows:
            self.map.insert("", "end", values=(dato, valor))

    def run_benchmarks(self):
        results = benchmark((100, 500, 1000), 3)
        self.clear_table()
        for result in results:
            self.map.insert("", "end", values=(
                f"{result['nodes']} nodos",
                f"BFS {result['bfs_ms']:.3f} ms | "
                f"DFS {result['dfs_ms']:.3f} ms | "
                f"Dijkstra {result['dijkstra_ms']:.3f} ms",
            ))
        self.map.insert("", "end", values=(
            "Complejidad",
            "BFS/DFS: O(V+E). Dijkstra: O((V+E) log V)",
        ))
        self.map.insert("", "end", values=(
            "Análisis",
            "Dijkstra crece con el tamaño del grafo; BFS y DFS son lineales. "
            "Las pequeñas diferencias de milisegundos pueden variar por el hardware.",
        ))


if __name__ == "__main__":
    root = Tk()
    RescueNetApp(root)
    root.mainloop()
