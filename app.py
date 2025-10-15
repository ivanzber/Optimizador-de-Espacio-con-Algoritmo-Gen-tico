# app.py
import streamlit as st
from dataclasses import dataclass, asdict
from typing import List, Dict, Tuple
import random
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from copy import deepcopy

st.set_page_config(layout="wide", page_title="Optimizador Genético de Espacio", initial_sidebar_state="auto")

# ----------------------------
# MODELOS Y LÓGICA DE OPTIMIZACIÓN
# ----------------------------

@dataclass
class Item:
    name: str
    benefit: float  # %
    height: float   # m
    width: float    # m
    value: float    # $
    color: str

# --- Funciones de Utilidad y Evaluación ---

def compute_unit_area(item: Item) -> float:
    """Calcula el área de un solo ítem."""
    return item.height * item.width

def get_effective_value(item: Item) -> float:
    """Calcula el valor efectivo (ganancia) de un ítem."""
    return (item.value * item.benefit) / 100.0

def evaluate_solution(items: List[Item], quantities: List[int], max_area: float) -> Dict:
    """Evalúa una solución (individuo) y devuelve un diccionario con métricas."""
    total_area = sum(compute_unit_area(it) * q for it, q in zip(items, quantities))
    total_value = sum(get_effective_value(it) * q for it, q in zip(items, quantities))
    
    feasible = total_area <= max_area
    
    return {
        "quantities": quantities,
        "total_area": round(total_area, 2),
        "total_value": round(total_value, 2),
        "feasible": feasible
    }

# --- Algoritmo Genético ---

def _evaluate_fitness(individuo: List[int], items: List[Item], max_area: float, penalizacion: float = 1000.0) -> float:
    """Función de fitness para el algoritmo genético."""
    area = sum(compute_unit_area(it) * q for q, it in zip(individuo, items))
    ganancia = sum(get_effective_value(it) * q for q, it in zip(individuo, items))
    
    if area <= max_area:
        return ganancia
    else:
        exceso = area - max_area
        return ganancia - penalizacion * exceso

def _select_tournament(poblacion: List[List[int]], fitness: List[float], k: int) -> List[int]:
    """Selección por torneo."""
    seleccionados_idx = random.sample(range(len(poblacion)), k)
    mejor_idx = max(seleccionados_idx, key=lambda i: fitness[i])
    return deepcopy(poblacion[mejor_idx])

def _crossover_uniform(p1: List[int], p2: List[int]) -> Tuple[List[int], List[int]]:
    """Cruce uniforme."""
    h1, h2 = p1[:], p2[:]
    for i in range(len(p1)):
        if random.random() < 0.5:
            h1[i], h2[i] = h2[i], h1[i]
    return h1, h2

def _mutate(individuo: List[int], items_len: int, prob_mut: float) -> List[int]:
    """
    Mutación: cambia la cantidad de un ítem aleatorio.
    Se ha ajustado para no usar max_each explícitamente, permitiendo más flexibilidad.
    Se intentará sumar o restar una pequeña cantidad o reasignar aleatoriamente.
    """
    for i in range(items_len): # Usamos items_len en lugar de len(individuo) para mayor claridad
        if random.random() < prob_mut:
            if random.random() < 0.5: # 50% de probabilidad de sumar o restar
                individuo[i] = max(0, individuo[i] + random.randint(-2, 2)) # Pequeño ajuste
            else: # 50% de probabilidad de reasignar
                individuo[i] = random.randint(0, 15) # Valor de cantidad aleatoria, se puede ajustar este límite
            
            # Asegurarse de que la cantidad no sea negativa
            individuo[i] = max(0, individuo[i])
    return individuo

def optimize_genetic_algorithm(items: List[Item], max_area: float, ga_params: Dict, progress_bar) -> Dict:
    """
    Ejecuta el algoritmo genético para encontrar la combinación óptima de ítems.
    Ahora no usa 'max_each' para la generación de individuos, el algoritmo decide.
    """
    pop_size = ga_params["pop_size"]
    generations = ga_params["generations"]
    prob_crossover = ga_params["prob_crossover"]
    prob_mutation = ga_params["prob_mutation"]
    tournament_k = ga_params["tournament_k"]
    elitism_n = ga_params["elitism_n"]
    
    items_len = len(items)

    # 1. Inicialización: Generar individuos con cantidades aleatorias.
    # El límite superior (ej. 15) es arbitrario para iniciar, el AG lo refinará.
    poblacion = [[random.randint(0, 15) for _ in items] for _ in range(pop_size)]
    
    mejor_global = None
    mejor_fitness = float('-inf')

    # 2. Bucle Evolutivo
    for gen in range(generations):
        fitness_vals = [_evaluate_fitness(ind, items, max_area) for ind in poblacion]
        pares = sorted(zip(poblacion, fitness_vals), key=lambda x: x[1], reverse=True)
        
        # Guardar el mejor individuo factible encontrado hasta ahora
        # Recorremos para asegurarnos que sea factible (dentro del área)
        for ind, fit in pares:
            current_area = sum(compute_unit_area(it) * q for q, it in zip(ind, items))
            if current_area <= max_area: # Solo considera soluciones factibles para el mejor global
                if fit > mejor_fitness:
                    mejor_fitness = fit
                    mejor_global = deepcopy(ind)
                break 
        
        # 3. Creación de la nueva población (incluyendo elitismo)
        nueva_poblacion = [deepcopy(p[0]) for p in pares[:elitism_n]]

        # 4. Reproducción (cruces y mutaciones)
        while len(nueva_poblacion) < pop_size:
            padre1 = _select_tournament(poblacion, fitness_vals, tournament_k)
            padre2 = _select_tournament(poblacion, fitness_vals, tournament_k)
            
            hijo1, hijo2 = padre1, padre2
            if random.random() < prob_crossover:
                hijo1, hijo2 = _crossover_uniform(padre1, padre2)

            nueva_poblacion.append(_mutate(hijo1, items_len, prob_mutation))
            if len(nueva_poblacion) < pop_size:
                nueva_poblacion.append(_mutate(hijo2, items_len, prob_mutation))

        poblacion = nueva_poblacion
        progress_bar.progress((gen + 1) / generations)

    if mejor_global is None:
        return {"feasible": False, "message": "No se encontró una solución factible. Intenta con más generaciones, población, o ajusta los artículos."}

    final_solution = evaluate_solution(items, mejor_global, max_area)
    final_solution["message"] = "Optimización completada con éxito."
    return final_solution

# --- Visualización ---

def compute_placements(items: List[Item], quantities: List[int], area_width_m: float = 7.0, scale_px_per_m: int = 70, padding_px: int = 10):
    area_height_m = 50.0 / area_width_m
    placements = []
    container_w = int(area_width_m * scale_px_per_m)
    container_h = int(area_height_m * scale_px_per_m)
    current_x, current_y, row_height = padding_px, padding_px, 0
    
    flat_items = []
    for idx, item in enumerate(items):
        flat_items.extend([item] * quantities[idx])
    
  
    flat_items.sort(key=lambda x: x.height * x.width, reverse=True)
    
    for i, item in enumerate(flat_items):
        w_px = int(item.width * scale_px_per_m)
        h_px = int(item.height * scale_px_per_m)
        
        if current_x + w_px > container_w - padding_px:
            current_x = padding_px
            current_y += row_height + 5
            row_height = 0
            
        if current_y + h_px > container_h - padding_px:
            st.warning("No todos los ítems caben en la visualización con esta distribución.")
            break
            
        placements.append({
            "x": current_x, "y": current_y, "w": w_px, "h": h_px,
            "color": item.color, "name": item.name
        })
        current_x += w_px + 5
        row_height = max(row_height, h_px)
        
    return placements, container_w, container_h

# ----------------------------
# INTERFAZ GRÁFICA (STREAMLIT)
# ----------------------------

st.title("🔷 Optimizador de Espacio con Algoritmo Genético")
st.markdown("Maximiza el valor total (valor × beneficio%) de ítems dentro de un área disponible, usando un algoritmo evolutivo que determina las cantidades óptimas.")

if "items" not in st.session_state:
    st.session_state["items"] = [
        asdict(Item(name="Nevera", benefit=50.0, height=1.5, width=1.2, value=900000.0, color="#2563EB")),
        asdict(Item(name="TV", benefit=40.0, height=0.3, width=0.4, value=1200000.0, color="#10B981")),
        asdict(Item(name="Ventilador", benefit=20.0, height=1.0, width=0.5, value=120000.0, color="#F59E0B")),
    ]

with st.sidebar:
    st.header("Parámetros de Simulación")
    max_area = st.number_input("Área Disponible (m²)", value=50.0, min_value=1.0, step=1.0, help="El área total que no se puede exceder.")
    
   
    
    st.markdown("---")
    st.header("Configuración del Algoritmo Genético")
    pop_size = st.slider("Tamaño de Población", 20, 500, 100, step=10)
    generations = st.slider("Número de Generaciones", 10, 1000, 100, step=10) # Aumentado por defecto para mejor exploración
    prob_crossover = st.slider("Probabilidad de Cruce", 0.0, 1.0, 0.7, step=0.05)
    prob_mutation = st.slider("Probabilidad de Mutación", 0.0, 1.0, 0.2, step=0.05) # Ajustado a 0.2 para mayor exploración
    elitism_n = st.slider("Elitismo (N mejores)", 1, 10, 2, step=1)
    tournament_k = st.slider("Tamaño de Torneo (k)", 2, 10, 3, step=1)
    
    ga_params = {
        "pop_size": pop_size, 
        "generations": generations, 
        "prob_crossover": prob_crossover,
        "prob_mutation": prob_mutation, 
        "elitism_n": elitism_n, 
        "tournament_k": tournament_k,
    }

left_col, right_col = st.columns([1, 1.2], gap="large")

with left_col:
    st.subheader("📦 Catálogo de Artículos")
    items_data = st.session_state["items"]
    to_delete = None
    
    for i, item_dict in enumerate(items_data):
        with st.expander(f"**{i+1}. {item_dict.get('name', 'Nuevo Ítem')}**", expanded=True):
            c1, c2, c3 = st.columns([2, 1, 1])
            item_dict["name"] = c1.text_input("Nombre", item_dict["name"], key=f"name_{i}")
            item_dict["value"] = c2.number_input("Valor ($)", value=float(item_dict.get("value", 0.0)), min_value=0.0, key=f"value_{i}")
            item_dict["benefit"] = c3.number_input("Beneficio (%)", value=float(item_dict.get("benefit", 0.0)), min_value=0.0, max_value=100.0, key=f"benefit_{i}")
            
            c4, c5, c6, c7 = st.columns(4)
            item_dict["height"] = c4.number_input("Alto (m)", value=float(item_dict.get("height", 0.1)), min_value=0.1, key=f"h_{i}")
            item_dict["width"] = c5.number_input("Ancho (m)", value=float(item_dict.get("width", 0.1)), min_value=0.1, key=f"w_{i}")
            item_dict["color"] = c6.color_picker("Color", item_dict["color"], key=f"color_{i}")
            
            area_unit = item_dict.get("height", 0.1) * item_dict.get("width", 0.1)
            c7.metric("Área/u", f"{area_unit:.2f} m²")

            if st.button("Eliminar Ítem", key=f"del_{i}", type="secondary"):
                to_delete = i

    if to_delete is not None:
        items_data.pop(to_delete)
        st.experimental_rerun()

    if st.button("➕ Agregar Nuevo Ítem", type="primary"):
        items_data.append(asdict(Item(name="Nuevo Ítem", benefit=10.0, height=1.0, width=1.0, value=1000.0, color="#888888")))
        st.experimental_rerun()

with right_col:
    st.subheader("📈 Resultados de la Optimización")
    
    if st.button("🧬 Ejecutar Optimización Genética", type="primary", use_container_width=True):
        items_list = [Item(**d) for d in st.session_state["items"]]
        if not items_list:
            st.error("Debes agregar al menos un artículo para optimizar.")
        else:
            progress_bar = st.progress(0, text="Iniciando evolución...")
            with st.spinner("Evolucionando soluciones..."):
                best_solution = optimize_genetic_algorithm(items_list, max_area, ga_params, progress_bar)
                st.session_state["last_result"] = best_solution
                st.session_state["last_items"] = [asdict(it) for it in items_list]
            progress_bar.progress(1.0, text="¡Optimización Completa!")

    last_result = st.session_state.get("last_result")
    
    if last_result:
        if last_result["feasible"]:
            st.success(last_result.get("message", "Solución óptima encontrada."))
            
            tab1, tab2 = st.tabs(["📊 Resumen", "🗺️ Visualización de Distribución"])
            
            with tab1:
                st.markdown("#### Métricas Generales")
                m1, m2, m3 = st.columns(3)
                m1.metric("Valor Total Optimizado", f"${last_result['total_value']:,.0f}")
                m2.metric("Área Utilizada", f"{last_result['total_area']:.2f} / {max_area} m²")
                m3.metric("Área Restante", f"{max_area - last_result['total_area']:.2f} m²")
                
                st.markdown("#### Desglose por Artículo")
                result_items = []
                quantities = last_result["quantities"]
                items_from_run = [Item(**d) for d in st.session_state["last_items"]]

                for i, item in enumerate(items_from_run):
                    q = quantities[i]
                    if q > 0:
                        unit_area = compute_unit_area(item)
                        result_items.append({
                            "Artículo": item.name,
                            "Cantidad": q,
                            "Valor Total": get_effective_value(item) * q,
                            "Área Total": unit_area * q
                        })
                
                if result_items:
                    df = pd.DataFrame(result_items)
                    st.dataframe(df.style.format({
                        "Valor Total": "${:,.0f}",
                        "Área Total": "{:.2f} m²"
                    }), use_container_width=True)
                else:
                    st.info("La mejor solución no incluyó ningún artículo.")

            with tab2:
                items_visual = [Item(**d) for d in st.session_state["last_items"]]
                placements, cw, ch = compute_placements(items_visual, last_result["quantities"])
                
                fig, ax = plt.subplots(figsize=(8, 8 * (ch/cw) if cw > 0 else 8))
                ax.add_patch(patches.Rectangle((0,0), cw, ch, facecolor="#f0f2f6"))
                
                for x in range(0, cw, 70): ax.axvline(x, color='#e0e0e0', linestyle='--', linewidth=0.5)
                for y in range(0, ch, 70): ax.axhline(y, color='#e0e0e0', linestyle='--', linewidth=0.5)

                for p in placements:
                    rect = patches.Rectangle((p["x"], ch - p["y"] - p["h"]), p["w"], p["h"],
                                             linewidth=1.5, edgecolor="white", facecolor=p["color"], alpha=0.9)
                    ax.add_patch(rect)
                    ax.text(p["x"] + p["w"]/2, ch - p["y"] - p["h"]/2, p["name"],
                            ha="center", va="center", fontsize=9, color="white", weight="bold")

                ax.set_xlim(0, cw)
                ax.set_ylim(0, ch)
                ax.axis("off")
                st.pyplot(fig)
                st.caption(f"Visualización aproximada. El área total es de {max_area} m².")
                
        else:
            st.error(last_result.get("message", "No se encontró una solución factible."))
    else:
        st.info("Configura los artículos y parámetros, luego presiona 'Ejecutar Optimización Genética' para ver los resultados.")

# --- Footer ---
st.markdown("---")
st.subheader("Modelo de Optimización (Algoritmo Genético)")
st.markdown(
    r"""
- **Objetivo**: Maximizar $z = \sum_{i} \left( \text{valor}_i \cdot \frac{\text{beneficio}_i}{100} \right) \cdot x_i$
- **Restricción Principal**: $\sum_{i} (\text{alto}_i \cdot \text{ancho}_i) \cdot x_i \leq \text{Área Disponible}$
- **Restricción de Cantidad**: $x_i \geq 0$ (el algoritmo determina las cantidades óptimas)
    
Donde $x_i$ es la cantidad de unidades del ítem $i$.
"""
)