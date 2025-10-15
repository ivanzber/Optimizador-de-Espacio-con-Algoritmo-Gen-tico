Optimizador de Espacio con Algoritmo Genético

Esta es una aplicación web interactiva desarrollada en Streamlit que resuelve un problema de optimización de espacio, análogo al "Problema de la Mochila" (Knapsack Problem). La herramienta utiliza un **Algoritmo Genético** para determinar la combinación óptima de artículos que maximiza el valor total (ganancia) sin exceder un área disponible configurable.

Características Principales

Interfaz Gráfica Interactiva: Permite la gestión dinámica (crear, editar, eliminar) de un catálogo de artículos en tiempo real.
Motor de Optimización Genético: Implementa un Algoritmo Genético completo con operadores de selección por torneo, cruce uniforme, mutación y elitismo.
Parámetros Configurables: Ofrece control total sobre los hiperparámetros del AG (tamaño de población, número de generaciones, probabilidades de cruce y mutación) a través de la interfaz.
Visualización de Resultados: Muestra la solución óptima de forma clara con:
    Métricas clave (Valor total, Área utilizada).
    Una tabla de desglose con las cantidades por artículo.
    Una representación gráfica 2D de la distribución espacial.
Feedback en Tiempo Real: Una barra de progreso informa al usuario sobre el avance del proceso de optimización.

Tecnologías Utilizadas

Python 3.8+
Streamlit: Para la creación de la interfaz web interactiva.
Pandas: Para la manipulación y visualización de datos en tablas.
Matplotlib: Para la generación de la visualización 2D de los resultados.

Cómo Empezar

Sigue estas instrucciones para ejecutar la aplicación en tu máquina local.

Requisitos Previos

Tener Python 3.8 o una versión superior instalado.
Tener `pip` (el gestor de paquetes de Python) disponible en tu terminal.

Instalación

1.  Clona o descarga este repositorio** en una carpeta de tu elección.

2.  Abre una terminal** o línea de comandos y navega hasta la carpeta del proyecto.

3. (Recomendado) Crea y activa un entorno virtual para aislar las dependencias del proyecto:


    Activar en Windows
    .\.venv\Scripts\activate

    Activar en macOS/Linux
    source .venv/bin/activate
    
4.  Instala las librerías necesarias utilizando el archivo `requirements.txt`:
    
    pip install -r requirements.txt
    
 Uso

1.  Una vez instaladas las dependencias, ejecuta el siguiente comando en la terminal desde la carpeta del proyecto:
    
    streamlit run app.py
    
2.  La aplicación se iniciará y se abrirá automáticamente en tu navegador web. ¡Listo para usar!

