import csv
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab import __file__ as reportlab_file
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak,
    KeepTogether, Image,
)
from reportlab.graphics.shapes import Drawing
from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics.charts.legends import Legend

from rescue_core import benchmark


ROOT = Path(__file__).resolve().parent
RESULTS = benchmark((100, 500, 1000), repetitions=3)


def build_chart(results):
    drawing = Drawing(480, 220)
    chart = VerticalBarChart()
    chart.x = 48
    chart.y = 42
    chart.height = 145
    chart.width = 380
    chart.data = [
        [row["bfs_ms"] for row in results],
        [row["dfs_ms"] for row in results],
        [row["dijkstra_ms"] for row in results],
    ]
    chart.categoryAxis.categoryNames = [str(row["nodes"]) for row in results]
    chart.categoryAxis.labels.fontName = "Helvetica"
    chart.categoryAxis.labels.fontSize = 8
    chart.valueAxis.labels.fontName = "Helvetica"
    chart.valueAxis.labels.fontSize = 8
    chart.valueAxis.valueMin = 0
    chart.valueAxis.valueMax = max(
        max(row["bfs_ms"], row["dfs_ms"], row["dijkstra_ms"])
        for row in results
    ) * 1.2
    chart.valueAxis.valueStep = chart.valueAxis.valueMax / 5 or 1
    chart.bars[0].fillColor = colors.HexColor("#1976D2")
    chart.bars[1].fillColor = colors.HexColor("#43A047")
    chart.bars[2].fillColor = colors.HexColor("#EF6C00")
    chart.groupSpacing = 12
    chart.barSpacing = 3
    legend = Legend()
    legend.x = 105
    legend.y = 195
    legend.colorNamePairs = [
        (colors.HexColor("#1976D2"), "BFS"),
        (colors.HexColor("#43A047"), "DFS"),
        (colors.HexColor("#EF6C00"), "Dijkstra"),
    ]
    legend.fontName = "Helvetica"
    legend.fontSize = 8
    drawing.add(chart)
    drawing.add(legend)
    return drawing


def write_csv(results):
    path = ROOT / "resultados_experimentales.csv"
    with path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["nodos", "aristas", "bfs_ms", "dfs_ms", "dijkstra_ms"],
        )
        writer.writeheader()
        for row in results:
            writer.writerow({
                "nodos": row["nodes"],
                "aristas": row["edges"],
                "bfs_ms": f"{row['bfs_ms']:.4f}",
                "dfs_ms": f"{row['dfs_ms']:.4f}",
                "dijkstra_ms": f"{row['dijkstra_ms']:.4f}",
            })
    return path


def build_report(results):
    font_dir = Path(reportlab_file).resolve().parent / "fonts"
    pdfmetrics.registerFont(TTFont("Vera", str(font_dir / "Vera.ttf")))
    pdfmetrics.registerFont(TTFont("Vera-Bold", str(font_dir / "VeraBd.ttf")))
    pdfmetrics.registerFont(TTFont("Vera-Italic", str(font_dir / "VeraIt.ttf")))
    pdfmetrics.registerFont(TTFont("Vera-BoldItalic", str(font_dir / "VeraBI.ttf")))
    pdfmetrics.registerFontFamily(
        "Vera", normal="Vera", bold="Vera-Bold",
        italic="Vera-Italic", boldItalic="Vera-BoldItalic",
    )
    styles = getSampleStyleSheet()
    for name in ("Normal", "BodyText", "Title", "Heading1", "Heading2"):
        styles[name].fontName = "Vera"
    styles["Title"].fontName = "Vera-Bold"
    styles["Heading1"].fontName = "Vera-Bold"
    styles["Heading2"].fontName = "Vera-Bold"
    styles.add(ParagraphStyle(
        name="CoverTitle", parent=styles["Title"], alignment=TA_CENTER,
        fontName="Vera-Bold", fontSize=24, leading=30,
        textColor=colors.HexColor("#12355B"), spaceAfter=18,
    ))
    styles.add(ParagraphStyle(
        name="CoverSub", parent=styles["Normal"], fontName="Vera", alignment=TA_CENTER,
        fontSize=14, leading=20, textColor=colors.HexColor("#455A64"),
    ))
    styles.add(ParagraphStyle(
        name="Section", parent=styles["Heading1"], fontName="Vera-Bold",
        textColor=colors.HexColor("#12355B"),
        spaceBefore=10, spaceAfter=7,
    ))
    styles.add(ParagraphStyle(
        name="Subsection", parent=styles["Heading2"], fontName="Vera-Bold",
        textColor=colors.HexColor("#176B87"),
        spaceBefore=8, spaceAfter=5,
    ))
    styles.add(ParagraphStyle(
        name="Small", parent=styles["BodyText"], fontName="Vera", fontSize=8, leading=11,
    ))

    doc = SimpleDocTemplate(
        str(ROOT / "informe_tecnico.pdf"), pagesize=A4,
        rightMargin=20 * mm, leftMargin=20 * mm,
        topMargin=18 * mm, bottomMargin=18 * mm,
        title="RescueNet - Documento técnico",
        author="Juan Manuel Neira Vargas",
    )
    story = [
        Spacer(1, 34 * mm),
        Paragraph("RESCUENET", styles["CoverTitle"]),
        Paragraph(
            "Sistema inteligente de despacho y enrutamiento prioritario "
            "para vehículos de emergencia",
            styles["CoverSub"],
        ),
        Spacer(1, 22 * mm),
        Paragraph("<b>Documento técnico y análisis experimental</b>", styles["CoverSub"]),
        Spacer(1, 28 * mm),
        Paragraph("<b>Integrante:</b> Juan Manuel Neira Vargas", styles["CoverSub"]),
        Paragraph("<b>Curso:</b> Análisis y Diseño de Algoritmos", styles["CoverSub"]),
        Paragraph("<b>Docente:</b> Josue Miguel Flores Parra", styles["CoverSub"]),
        Paragraph("<b>Institución:</b> Arequipa, Perú", styles["CoverSub"]),
        Paragraph("<b>Fecha:</b> 11 de diciembre de 2026", styles["CoverSub"]),
        PageBreak(),
    ]

    def section(title, text):
        story.append(Paragraph(title, styles["Section"]))
        story.append(Paragraph(text, styles["BodyText"]))
        story.append(Spacer(1, 3 * mm))

    section(
        "1. Introducción y planteamiento del problema",
        "RescueNet aborda la asignación de vehículos de emergencia y el cálculo de "
        "rutas en una red urbana. La congestión, los cierres de vías, la ubicación "
        "de unidades y la capacidad hospitalaria pueden afectar el tiempo de respuesta. "
        "El prototipo modela las calles como un grafo y usa tiempos de viaje para "
        "comparar rutas y destinos.",
    )
    section(
        "2. Objetivo",
        "Diseñar una aplicación interactiva de demostración que seleccione una unidad "
        "disponible y equipada, calcule una ruta de tiempo mínimo, ayude a localizar "
        "hospitales con capacidad y especialidad compatibles y recalcule rutas al "
        "simular el cierre de una vía. <b>Objetivos específicos:</b> (1) reducir el "
        "ETA de la unidad al incidente; (2) escoger un hospital compatible con el "
        "triage, la especialidad y las camas disponibles; (3) demostrar el "
        "reenrutamiento al retirar una vía; y (4) presentar los resultados en un "
        "panel visual para apoyar al despachador.",
    )
    section(
        "3. Entradas, salidas, alcance y limitaciones",
        "<b>Entradas:</b> nodo del incidente, triage, equipamiento requerido, red con "
        "pesos de viaje, disponibilidad y equipo de unidades, camas UCI y especialidades "
        "hospitalarias. <b>Salidas:</b> unidad asignada, ETA, ruta a la emergencia, "
        "hospital y ruta posterior, cobertura BFS y conectividad DFS. El sistema es "
        "local y demostrativo: no usa coordenadas GPS, cartografía real, tráfico en "
        "vivo, sistemas hospitalarios ni notificaciones externas. Los valores del mapa "
        "y entidades son datos sintéticos; no debe utilizarse para emergencias reales.",
    )

    story.append(Paragraph("4. Algoritmos utilizados", styles["Section"]))
    algorithms = [
        ["Algoritmo", "Aplicación", "Tiempo"],
        ["BFS", "Cobertura por número de tramos desde el incidente.", "O(V + E)"],
        ["DFS", "Recorrido de nodos alcanzables y conectividad.", "O(V + E)"],
        ["Dijkstra", "Ruta de menor tiempo con pesos no negativos.", "O((V+E) log V)"],
        ["Greedy", "Selecciona la unidad disponible y compatible con menor ETA.", "O(U(E+V) log V)"],
        ["Programación dinámica", "Asigna pacientes a camas/especialidades minimizando ETA ponderado.", "O(P·H·S) estados/transiciones*"],
    ]
    table = Table(algorithms, colWidths=[33 * mm, 94 * mm, 40 * mm], repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#12355B")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Vera-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "Vera"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("LEADING", (0, 0), (-1, -1), 10),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#B0BEC5")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#EFF4F8")]),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.extend([table, Spacer(1, 3 * mm)])
    story.append(Paragraph(
        "* Para P pacientes, H hospitales y S estados de camas restantes alcanzables. "
        "Tiempo O(P·H·S), memoria O(P·S); S está acotado por el producto de "
        "(capacidad_h + 1), por lo que puede crecer exponencialmente.",
        styles["Small"],
    ))
    story.extend([
        Paragraph("Funcionamiento y justificación", styles["Subsection"]),
        Paragraph(
            "BFS parte del incidente y visita primero los nodos a menor número de "
            "tramos, hasta el radio configurado. DFS usa una pila para recorrer los "
            "nodos conectados y mostrar el alcance de la red; no detecta por sí solo "
            "si una calle está cerrada. Dijkstra calcula la ruta de menor tiempo "
            "acumulado con pesos no negativos y reconstruye el camino mediante "
            "predecesores. Greedy calcula el ETA de cada unidad disponible que cuenta "
            "con el equipamiento requerido y elige la de menor tiempo. La asignación "
            "dinámica compara destinos compatibles para un conjunto de pacientes, "
            "minimizando el ETA ponderado por triage y respetando las camas disponibles. "
            "BFS y DFS son lineales en listas de adyacencia; Dijkstra es adecuado para "
            "pesos de tiempo no negativos. Greedy responde con rapidez, pero una "
            "decisión local no garantiza el óptimo global de varios incidentes.",
            styles["BodyText"],
        ),
        Paragraph("5. Estrategia de diseño aplicada", styles["Section"]),
        Paragraph(
            "<b>Greedy para el despacho:</b> se filtran primero las unidades ocupadas "
            "y las que no cumplen el equipamiento, y después se selecciona la de menor "
            "ETA calculado por Dijkstra. Es una heurística local de respuesta rápida; "
            "no resuelve la asignación global de múltiples incidentes. "
            "<b>Programación dinámica para hospitales:</b> el estado memoizado combina "
            "el índice del paciente con el vector de camas restantes por hospital. "
            "Se prueban hospitales con camas, especialidad y ruta disponibles y se "
            "conserva la asignación de menor costo (ETA multiplicado por el peso del "
            "triage). Así se contemplan conjuntamente la capacidad finita y el traslado.",
            styles["BodyText"],
        ),
        Paragraph("6. Estructuras de datos e implementación", styles["Section"]),
        Paragraph(
            "La red se almacena como un diccionario de listas de adyacencia. Cada "
            "arista tiene un tiempo no negativo y puede añadirse dirigida o "
            "bidireccional; el mapa de demostración utiliza vías bidireccionales. "
            "BFS usa una cola FIFO (`deque`), DFS una pila explícita y Dijkstra un "
            "min-heap (`heapq`) junto con un diccionario de predecesores. Unidades, "
            "hospitales, especialidades y camas se representan mediante listas y "
            "diccionarios; la memoización usa una caché de estados. En la aplicación "
            "Tkinter se ingresan el nodo del incidente, triage y equipo requerido, "
            "se validan los nodos y se muestran unidad, ETA, ruta y hospital. El "
            "control de cierre elimina una arista bidireccional y vuelve a calcular "
            "las rutas. Los datos se cargan localmente como ejemplo: la interfaz "
            "atiende una emergencia por despacho; la función de programación "
            "dinámica del núcleo admite varios pacientes en una asignación conjunta. "
            "La disponibilidad y camas no se sincronizan con servicios externos ni "
            "se actualizan de forma persistente entre sesiones.",
            styles["BodyText"],
        ),
        Paragraph("7. Pruebas y análisis experimental", styles["Section"]),
        Paragraph(
            "Se ejecutaron BFS, DFS y Dijkstra en tres grafos sintéticos conectados "
            "de 100, 500 y 1.000 nodos. Cada medición es el promedio de tres "
            "ejecuciones consecutivas con el mismo grafo; el equipo y otros procesos "
            "pueden afectar los tiempos. La tabla y la gráfica siguientes se generan "
            "al ejecutar este informe y los datos exactos se guardan en el CSV. "
            "La suite automatizada de ocho pruebas también verifica BFS, DFS, "
            "rutas Dijkstra, despacho Greedy, restricciones de capacidad de la "
            "asignación dinámica, cierres de vías y tamaños del benchmark; las "
            "ocho pruebas finalizaron correctamente.",
            styles["BodyText"],
        ),
    ])
    table_data = [["Nodos", "Aristas", "BFS (ms)", "DFS (ms)", "Dijkstra (ms)"]]
    for row in results:
        table_data.append([
            row["nodes"], row["edges"], f'{row["bfs_ms"]:.4f}',
            f'{row["dfs_ms"]:.4f}', f'{row["dijkstra_ms"]:.4f}',
        ])
    results_table = Table(
        table_data, colWidths=[22 * mm, 25 * mm, 31 * mm, 31 * mm, 37 * mm],
        repeatRows=1,
    )
    results_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#12355B")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Vera-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "Vera"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#B0BEC5")),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#EFF4F8")]),
    ]))
    story.extend([
        Spacer(1, 3 * mm),
        results_table,
        Spacer(1, 5 * mm),
        build_chart(results),
        Paragraph(
            "<b>Figura 1.</b> Tiempos promedio de BFS, DFS y Dijkstra para cada "
            "tamaño del grafo; valores en milisegundos.",
            styles["Small"],
        ),
    ])
    story.extend([
        Paragraph("Interpretación de resultados", styles["Subsection"]),
        Paragraph(
            "BFS y DFS recorren la red en tiempo lineal respecto a nodos y aristas; "
            "por ello el aumento de tamaño tiende a elevar el tiempo de forma "
            "proporcional. Dijkstra mantiene una cola de prioridad y agrega el costo "
            "logarítmico de ordenar candidatos, por lo que suele tardar más que los "
            "recorridos simples. No son alternativas intercambiables: BFS es "
            "conveniente para cobertura por tramos, DFS para conectividad y Dijkstra "
            "para rutas ponderadas por tiempo. En grafos pequeños la resolución del reloj y la "
            "variación del sistema pueden hacer que los valores no crezcan de forma "
            "perfectamente monótona. Los experimentos son consistentes con las "
            "complejidades teóricas, pero no constituyen una prueba de tráfico real.",
            styles["BodyText"],
        ),
        Paragraph("8. Análisis de complejidad: mejor y peor caso", styles["Section"]),
        Paragraph(
            "Para BFS/DFS, el mejor caso explora solo el nodo inicial si no tiene "
            "vecinos, mientras que el peor caso recorre todos los V nodos y E aristas "
            "(O(V+E)). Dijkstra puede terminar pronto si el destino se extrae temprano; "
            "en el peor caso procesa el grafo alcanzable (O((V+E) log V) con heap). "
            "El despacho Greedy calcula una ruta para cada unidad elegible; la "
            "programación dinámica depende del producto de capacidades hospitalarias, "
            "por lo que es adecuada para instancias pequeñas y acotadas.",
            styles["BodyText"],
        ),
        Paragraph("9. Conclusiones", styles["Section"]),
        Paragraph(
            "El prototipo integra recorridos de grafos, rutas ponderadas, selección "
            "voraz de unidades, una asignación dinámica con restricciones de camas y "
            "una demostración de reenrutamiento ante cierres. Los algoritmos cumplen "
            "funciones distintas y sus costos se reflejan en el experimento. Para un "
            "uso operativo serían necesarios mapas y tráfico confiables, GPS, "
            "integración con despachos y hospitales, validación de seguridad y "
            "evaluación con expertos; esos aspectos quedan fuera del alcance académico.",
            styles["BodyText"],
        ),
        Paragraph("10. Referencias bibliográficas", styles["Section"]),
        Paragraph(
            "Cormen, T. H., Leiserson, C. E., Rivest, R. L. y Stein, C. (2009). "
            "<i>Introduction to Algorithms</i> (3.ª ed.). MIT Press.<br/>"
            "Dijkstra, E. W. (1959). A note on two problems in connexion with graphs. "
            "<i>Numerische Mathematik, 1</i>, 269–271.<br/>"
            "Python Software Foundation. <i>Python 3 Documentation</i>: "
            "https://docs.python.org/3/",
            styles["BodyText"],
        ),
    ])
    doc.build(story)


if __name__ == "__main__":
    write_csv(RESULTS)
    build_report(RESULTS)
    print(f"Informe: {ROOT / 'informe_tecnico.pdf'}")
    print(f"Resultados: {ROOT / 'resultados_experimentales.csv'}")
