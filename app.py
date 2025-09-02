import streamlit as st
import os
import glob
from file_processing import load_documents_from_file
from graph import create_graph_from_documents
from index import save_graph, load_graph
from search import search_graph
from ollama_client import Ollama
from openai_client import OpenAI

# --- Helper Functions ---

def get_existing_graphs():
    """Obtiene la lista de archivos de grafo existentes"""
    graph_files = glob.glob("*.graph")
    if graph_files:
        # Extraer solo el nombre del documento (sin la extensión .graph)
        graph_names = [os.path.splitext(f)[0] for f in graph_files]
        return graph_names, graph_files
    return [], []

def get_or_create_graph(file_path):
    """
    Obtiene o crea un grafo mejorado con configuraciones avanzadas.
    """
    graph_path = f"{file_path}.graph"
    if os.path.exists(graph_path):
        graph = load_graph(graph_path)
        
        # Verificar si el grafo necesita actualizarse con las nuevas mejoras
        if graph and not hasattr(graph, 'graph') or 'metricas' not in graph.graph:
            st.info("📊 Actualizando grafo existente con mejoras...")
            with st.spinner('Aplicando mejoras al grafo existente...'):
                # El grafo será mejorado automáticamente en la primera consulta
                pass
        
        return graph
    else:
        with st.spinner('Creando grafo avanzado desde documento...'):
            documents = load_documents_from_file(file_path)
            if documents:
                # Obtener configuraciones de la sesión
                umbral_similitud = st.session_state.get('umbral_similitud', 0.3)
                
                # Crear grafo con configuraciones mejoradas
                graph = create_graph_from_documents(
                    documents=documents,
                    umbral_similitud=umbral_similitud,
                    chunk_size=800,
                    chunk_overlap=100,
                    modelo_embedding="tinyllama"
                )
                
                save_graph(graph, graph_path)
                
                # Mostrar métricas del grafo creado
                if 'metricas' in graph.graph:
                    metricas = graph.graph['metricas']
                    st.success(f"""
                    ✅ Grafo creado exitosamente:
                    - **Nodos:** {metricas['total_nodos']}
                    - **Conexiones:** {metricas['total_aristas']}
                    - **Densidad:** {metricas['densidad']:.3f}
                    - **Componentes:** {metricas['componentes_conexas']}
                    """)
                
                return graph
            else:
                st.error("No se pudo cargar el documento.")
                return None

def load_existing_graph(graph_file):
    """Carga un grafo existente desde el archivo seleccionado"""
    try:
        return load_graph(graph_file)
    except Exception as e:
        st.error(f"Error al cargar el grafo: {e}")
        return None

def render_chat_interface(graph, document_name="documento"):
    """Renderiza la interfaz de chat para hacer preguntas al grafo cargado"""
    st.success(f"¡Grafo de '{document_name}' cargado correctamente!")
    
    query = st.text_input("Haz una pregunta sobre el documento:")

    if st.button("Obtener Respuesta"):
        if query:
            with st.spinner('Buscando respuestas...'):
                # Configurar parámetros según la opción seleccionada
                llm_option = st.session_state.get('llm_option', 'Ollama')
                model_name = st.session_state.get('model_name', 'tinyllama')
                api_key = st.session_state.get('api_key', None)
                
                # Configurar método de búsqueda
                metodo_busqueda = st.session_state.get('metodo_busqueda', 'auto')
                
                # Realizar búsqueda con el nuevo sistema
                results = search_graph(
                    query=query,
                    graph=graph,
                    metodo=metodo_busqueda,
                    llm_tipo=llm_option.lower(),
                    modelo=model_name,
                    api_key=api_key
                )
                
                # Mostrar resultados según el tipo de respuesta
                if isinstance(results, dict):
                    # Respuesta avanzada con metadata
                    st.write("**Respuesta:**")
                    st.write(results['respuesta'])
                    
                    # Mostrar información adicional en un expander
                    with st.expander("ℹ️ Información adicional", expanded=False):
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.metric("Confianza", f"{results.get('confianza', 0.0):.2f}")
                            st.write(f"**Método usado:** {results.get('metodo', 'desconocido')}")
                            
                            if 'comunidades_usadas' in results and results['comunidades_usadas']:
                                st.write(f"**Comunidades consultadas:** {len(results['comunidades_usadas'])}")
                        
                        with col2:
                            if 'verificacion' in results and results['verificacion']:
                                verificacion = results['verificacion']
                                if 'advertencias' in verificacion and verificacion['advertencias']:
                                    st.warning("⚠️ Advertencias:")
                                    for advertencia in verificacion['advertencias']:
                                        st.write(f"• {advertencia}")
                        
                        # Mostrar estadísticas del grafo si están disponibles
                        try:
                            from search import obtener_estadisticas_busqueda
                            stats = obtener_estadisticas_busqueda(graph)
                            
                            st.write("**Estadísticas del grafo:**")
                            col_stats1, col_stats2, col_stats3 = st.columns(3)
                            with col_stats1:
                                st.metric("Nodos", stats['num_nodos'])
                            with col_stats2:
                                st.metric("Aristas", stats['num_aristas'])  
                            with col_stats3:
                                st.metric("Densidad", f"{stats['densidad']:.3f}")
                                
                            if stats.get('tiene_comunidades'):
                                st.write(f"✅ Comunidades detectadas: {stats.get('num_comunidades', 0)}")
                            if stats.get('tiene_resumenes'):
                                st.write("✅ Resúmenes de comunidades disponibles")
                                
                        except Exception as e:
                            st.write(f"Error obteniendo estadísticas: {e}")
                
                else:
                    # Respuesta básica (lista de strings) - mantener compatibilidad
                    if llm_option == "Ollama":
                        llm = Ollama(model_name=model_name)
                    elif llm_option == "OpenAI":
                        if api_key:
                            llm = OpenAI(model_name=model_name, api_key=api_key)
                        else:
                            st.error("Por favor ingresa tu API key de OpenAI.")
                            st.stop()
                    
                    context = "\n".join(results)
                    prompt = f"<think>Please, think carefully and step by step the following information: Here is some context from a document:<wait>\n{context}\n\n</wait>Based on this context, please answer the following question: {query}</think>"

                    answer = llm.invoke(prompt)
                    st.write("**Respuesta:**")
                    st.write(answer)
                    
                    with st.expander("📄 Contexto utilizado", expanded=False):
                        for i, resultado in enumerate(results, 1):
                            st.write(f"**Fragmento {i}:**")
                            st.write(resultado[:300] + "..." if len(resultado) > 300 else resultado)
                            st.write("---")
        else:
            st.warning("Por favor ingresa una pregunta.")

# --- Streamlit App ---

st.title("🤖 Chat con Documentos Locales")

# --- Sidebar ---
st.sidebar.title("⚙️ Configuración")

# Configuración de LLM
llm_option = st.sidebar.selectbox("Elige el LLM", ["Ollama", "OpenAI"])
st.session_state['llm_option'] = llm_option

api_key = None
if llm_option == "OpenAI":
    api_key = st.sidebar.text_input("Ingresa tu API Key de OpenAI", type="password")
    st.session_state['api_key'] = api_key

model_name = st.sidebar.text_input("Nombre del Modelo", value="tinyllama")
st.session_state['model_name'] = model_name

# Configuración avanzada de búsqueda
st.sidebar.markdown("---")
st.sidebar.subheader("🔍 Configuración de Búsqueda")

metodo_busqueda = st.sidebar.selectbox(
    "Método de Búsqueda",
    options=["auto", "basico", "avanzado", "hibrido"],
    index=0,
    help="""
    • Auto: Selección automática según el tamaño del grafo
    • Básico: Búsqueda por similitud simple (rápida)
    • Avanzado: Graph RAG con comunidades y resúmenes
    • Híbrido: Combina métodos avanzado y básico
    """
)
st.session_state['metodo_busqueda'] = metodo_busqueda

# Configuraciones adicionales si se usa método avanzado o híbrido
if metodo_busqueda in ["avanzado", "hibrido"]:
    st.sidebar.markdown("**Configuración Graph RAG:**")
    
    umbral_similitud = st.sidebar.slider(
        "Umbral de Similitud para Conexiones",
        min_value=0.1,
        max_value=0.8,
        value=0.3,
        step=0.1,
        help="Umbral mínimo para crear conexiones entre nodos"
    )
    st.session_state['umbral_similitud'] = umbral_similitud
    
    resolucion_comunidades = st.sidebar.slider(
        "Resolución Detección Comunidades",
        min_value=0.5,
        max_value=2.0,
        value=1.0,
        step=0.1,
        help="Controla el tamaño de las comunidades detectadas"
    )
    st.session_state['resolucion_comunidades'] = resolucion_comunidades

# Información del sistema
st.sidebar.markdown("---")
st.sidebar.subheader("📊 Estado del Sistema")

# Mostrar estadísticas si hay un grafo cargado
if 'current_graph' in st.session_state:
    try:
        from search import obtener_estadisticas_busqueda
        stats = obtener_estadisticas_busqueda(st.session_state['current_graph'])
        
        st.sidebar.metric("Nodos en el Grafo", stats['num_nodos'])
        st.sidebar.metric("Aristas", stats['num_aristas'])
        st.sidebar.metric("Densidad", f"{stats['densidad']:.3f}")
        
        if stats.get('graph_rag_disponible'):
            st.sidebar.success("✅ Graph RAG Disponible")
            
            if stats.get('tiene_comunidades'):
                st.sidebar.info(f"🏘️ {stats.get('num_comunidades', 0)} comunidades")
            
            if stats.get('tiene_resumenes'):
                st.sidebar.info("📄 Resúmenes disponibles")
        else:
            st.sidebar.warning("⚠️ Graph RAG no disponible")
            
    except Exception as e:
        st.sidebar.error(f"Error obteniendo estadísticas: {e}")

# Botón para limpiar caché de procesamiento
if st.sidebar.button("🧹 Limpiar Caché de Procesamiento"):
    if 'current_graph' in st.session_state:
        graph = st.session_state['current_graph']
        # Limpiar datos computados para regenerar
        if 'comunidades' in graph.graph:
            del graph.graph['comunidades']
        if 'resumenes_comunidades' in graph.graph:
            del graph.graph['resumenes_comunidades'] 
        if 'analisis_comunidades' in graph.graph:
            del graph.graph['analisis_comunidades']
        st.sidebar.success("Caché limpiado. Las comunidades se regenerarán en la próxima consulta.")

# --- Main Content ---

# Detectar grafos existentes
graph_names, graph_files = get_existing_graphs()

# Crear pestañas para organizar la interfaz
if graph_names:
    tab1, tab2 = st.tabs(["📁 Cargar Grafo Existente", "📄 Subir Nuevo Documento"])
    
    with tab1:
        st.write("### 🗂️ Grafos Disponibles")
        st.write("Selecciona un grafo existente para comenzar a chatear:")
        
        selected_graph = st.selectbox(
            "Documentos procesados disponibles:",
            options=graph_names,
            format_func=lambda x: f"📊 {x}"
        )
        
        col1, col2 = st.columns([1, 4])
        with col1:
            if st.button("🚀 Cargar Grafo", type="primary"):
                # Encontrar el archivo correspondiente
                selected_index = graph_names.index(selected_graph)
                graph_file = graph_files[selected_index]
                
                # Cargar el grafo
                with st.spinner(f'Cargando grafo de "{selected_graph}"...'):
                    graph = load_existing_graph(graph_file)
                    if graph:
                        st.session_state['current_graph'] = graph
                        st.session_state['current_document'] = selected_graph
                        st.rerun()
        
        with col2:
            if selected_graph:
                st.info(f"📋 Documento: **{selected_graph}**")
    
    with tab2:
        st.write("### 📤 Subir Nuevo Documento")
        uploaded_file = st.file_uploader(
            "Sube un documento para procesar", 
            type=["txt", "pdf", "csv", "docx", "xlsx", "html"]
        )
        
        if uploaded_file is not None:
            # Save the uploaded file to a temporary location
            with open(uploaded_file.name, "wb") as f:
                f.write(uploaded_file.getbuffer())

            graph = get_or_create_graph(uploaded_file.name)
            if graph:
                st.session_state['current_graph'] = graph
                st.session_state['current_document'] = uploaded_file.name
                st.rerun()

else:
    # Si no hay grafos existentes, mostrar solo la opción de subir
    st.write("### 📤 Subir Documento")
    st.write("No se encontraron grafos existentes. Sube un documento para comenzar:")
    
    uploaded_file = st.file_uploader(
        "Sube un documento", 
        type=["txt", "pdf", "csv", "docx", "xlsx", "html"]
    )
    
    if uploaded_file is not None:
        # Save the uploaded file to a temporary location
        with open(uploaded_file.name, "wb") as f:
            f.write(uploaded_file.getbuffer())

        graph = get_or_create_graph(uploaded_file.name)
        if graph:
            st.session_state['current_graph'] = graph
            st.session_state['current_document'] = uploaded_file.name
            st.rerun()

# --- Chat Interface ---
# Si hay un grafo cargado en session_state, mostrar la interfaz de chat
if 'current_graph' in st.session_state and 'current_document' in st.session_state:
    st.write("---")
    st.write("### 💬 Chat con el Documento")
    render_chat_interface(
        st.session_state['current_graph'], 
        st.session_state['current_document']
    )