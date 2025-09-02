
"""
Módulo de búsqueda avanzada integrado con Graph RAG.
Implementa búsqueda inteligente usando comunidades y resúmenes.
"""

import numpy as np
import networkx as nx
from typing import Dict, List, Any, Optional, Union
import logging
from langchain_ollama import OllamaEmbeddings

# Importar módulos del sistema Graph RAG mejorado
try:
    from community_detection import detectar_y_analizar_comunidades
    from community_summarization import crear_resumenes_comunidades
    from graph_rag_query_engine import GraphRAGQueryEngine
    GRAPH_RAG_DISPONIBLE = True
except ImportError as e:
    logging.warning(f"Módulos Graph RAG no disponibles: {e}")
    GRAPH_RAG_DISPONIBLE = False

logger = logging.getLogger(__name__)


def search_graph_basico(query: str, graph: nx.Graph, top_k: int = 5) -> List[str]:
    """
    Búsqueda básica por similitud de embeddings (método original).
    
    Args:
        query: Consulta del usuario
        graph: Grafo de NetworkX
        top_k: Número de resultados a retornar
        
    Returns:
        Lista de contenidos más similares
    """
    embeddings = OllamaEmbeddings(model="tinyllama")
    query_embedding = embeddings.embed_query(query)

    similarities = []
    for node, data in graph.nodes(data=True):
        node_embedding = data['embedding']
        similarity = np.dot(query_embedding, node_embedding) / (
            np.linalg.norm(query_embedding) * np.linalg.norm(node_embedding)
        )
        similarities.append((node, similarity))

    similarities.sort(key=lambda x: x[1], reverse=True)

    results = []
    for node, similarity in similarities[:top_k]:
        results.append(graph.nodes[node]['content'])

    return results


def search_graph_avanzado(
    query: str, 
    graph: nx.Graph,
    llm_tipo: str = "ollama",
    modelo: str = "tinyllama", 
    api_key: Optional[str] = None,
    usar_cache: bool = True
) -> Dict[str, Any]:
    """
    Búsqueda avanzada usando Graph RAG con comunidades y resúmenes.
    
    Args:
        query: Consulta del usuario
        graph: Grafo de NetworkX
        llm_tipo: Tipo de LLM ("ollama" o "openai")
        modelo: Nombre del modelo
        api_key: API key para OpenAI
        usar_cache: Si usar cache para comunidades/resúmenes
        
    Returns:
        Dict con respuesta completa y metadata
    """
    if not GRAPH_RAG_DISPONIBLE:
        logger.warning("Graph RAG no disponible, usando búsqueda básica")
        resultados_basicos = search_graph_basico(query, graph)
        return {
            'respuesta': "\n".join(resultados_basicos),
            'metodo': 'basico',
            'confianza': 0.5,
            'advertencias': ['Graph RAG no disponible']
        }
    
    try:
        # 1. Detectar comunidades si no están en el grafo
        if 'comunidades' not in graph.graph:
            logger.info("Detectando comunidades en el grafo...")
            comunidades, analisis = detectar_y_analizar_comunidades(
                graph, resolucion=1.0, metodo="leiden"
            )
            
            # Guardar en el grafo para reutilización
            graph.graph['comunidades'] = comunidades
            graph.graph['analisis_comunidades'] = analisis
        else:
            comunidades = graph.graph['comunidades']
            logger.info(f"Usando comunidades existentes ({len(set(comunidades.values()))} comunidades)")
        
        # 2. Generar resúmenes si no están en el grafo
        if 'resumenes_comunidades' not in graph.graph:
            logger.info("Generando resúmenes de comunidades...")
            resumenes = crear_resumenes_comunidades(
                graph, comunidades, llm_tipo, modelo, api_key
            )
            
            # Guardar en el grafo para reutilización
            graph.graph['resumenes_comunidades'] = resumenes
        else:
            resumenes = graph.graph['resumenes_comunidades']
            logger.info(f"Usando resúmenes existentes ({len(resumenes)} comunidades)")
        
        # 3. Crear motor de consultas Graph RAG
        query_engine = GraphRAGQueryEngine(
            graph=graph,
            comunidades=comunidades,
            resumenes_comunidades=resumenes,
            llm_tipo=llm_tipo,
            modelo=modelo,
            api_key=api_key
        )
        
        # 4. Procesar consulta
        resultado = query_engine.query(
            consulta=query,
            incluir_verificacion=True,
            incluir_contexto_detallado=True
        )
        
        resultado['metodo'] = 'graph_rag_avanzado'
        return resultado
        
    except Exception as e:
        logger.error(f"Error en búsqueda avanzada: {e}")
        # Fallback a búsqueda básica
        resultados_basicos = search_graph_basico(query, graph)
        return {
            'respuesta': "\n".join(resultados_basicos),
            'metodo': 'basico_fallback',
            'confianza': 0.3,
            'error': str(e)
        }


def search_graph_hibrido(
    query: str,
    graph: nx.Graph,
    llm_tipo: str = "ollama",
    modelo: str = "tinyllama",
    api_key: Optional[str] = None,
    peso_graph_rag: float = 0.7
) -> Dict[str, Any]:
    """
    Búsqueda híbrida que combina Graph RAG avanzado con búsqueda básica.
    
    Args:
        query: Consulta del usuario
        graph: Grafo de NetworkX
        llm_tipo: Tipo de LLM
        modelo: Nombre del modelo
        api_key: API key para OpenAI
        peso_graph_rag: Peso del Graph RAG vs búsqueda básica (0.0 - 1.0)
        
    Returns:
        Dict con respuesta híbrida
    """
    # Obtener respuestas de ambos métodos
    respuesta_avanzada = search_graph_avanzado(query, graph, llm_tipo, modelo, api_key)
    respuesta_basica = search_graph_basico(query, graph)
    
    # Combinar según el peso configurado
    if respuesta_avanzada.get('confianza', 0) >= 0.6:
        # Si Graph RAG tiene alta confianza, usarlo principalmente
        resultado_final = respuesta_avanzada.copy()
        resultado_final['contexto_adicional'] = respuesta_basica[:2]  # Agregar contexto básico
        resultado_final['metodo'] = 'hibrido_graph_rag_dominante'
    else:
        # Si Graph RAG tiene baja confianza, combinar más equilibradamente
        resultado_final = {
            'respuesta': f"Basándome en el análisis del documento:\n\n{respuesta_avanzada.get('respuesta', '')}\n\nInformación adicional relevante:\n{chr(10).join(respuesta_basica[:2])}",
            'confianza': min(0.8, respuesta_avanzada.get('confianza', 0.3) + 0.2),
            'metodo': 'hibrido_equilibrado',
            'graph_rag_result': respuesta_avanzada,
            'contexto_basico': respuesta_basica
        }
    
    return resultado_final


# Función principal compatible con el código existente
def search_graph(
    query: str, 
    graph: nx.Graph, 
    top_k: int = 5,
    metodo: str = "auto",
    llm_tipo: str = "ollama",
    modelo: str = "tinyllama",
    api_key: Optional[str] = None
) -> Union[List[str], Dict[str, Any]]:
    """
    Función de búsqueda principal con selección automática de método.
    
    Mantiene compatibilidad con el código existente mientras proporciona 
    capacidades avanzadas cuando están disponibles.
    
    Args:
        query: Consulta del usuario
        graph: Grafo de NetworkX
        top_k: Número de resultados (para método básico)
        metodo: Método a usar ("auto", "basico", "avanzado", "hibrido")
        llm_tipo: Tipo de LLM
        modelo: Nombre del modelo
        api_key: API key para OpenAI
        
    Returns:
        Lista de strings (método básico) o Dict con respuesta completa
    """
    logger.info(f"Iniciando búsqueda con método: {metodo}")
    
    if metodo == "basico":
        return search_graph_basico(query, graph, top_k)
    elif metodo == "avanzado":
        return search_graph_avanzado(query, graph, llm_tipo, modelo, api_key)
    elif metodo == "hibrido":
        return search_graph_hibrido(query, graph, llm_tipo, modelo, api_key)
    else:  # auto
        # Selección automática basada en disponibilidad y tamaño del grafo
        num_nodos = graph.number_of_nodes()
        
        if not GRAPH_RAG_DISPONIBLE or num_nodos < 10:
            # Para grafos pequeños o sin Graph RAG, usar búsqueda básica
            logger.info("Usando búsqueda básica (grafo pequeño o Graph RAG no disponible)")
            return search_graph_basico(query, graph, top_k)
        elif num_nodos > 100:
            # Para grafos grandes, usar método híbrido
            logger.info("Usando búsqueda híbrida (grafo grande)")
            return search_graph_hibrido(query, graph, llm_tipo, modelo, api_key)
        else:
            # Para grafos medianos, usar método avanzado
            logger.info("Usando búsqueda avanzada (grafo mediano)")
            return search_graph_avanzado(query, graph, llm_tipo, modelo, api_key)


def obtener_estadisticas_busqueda(graph: nx.Graph) -> Dict[str, Any]:
    """
    Obtiene estadísticas del sistema de búsqueda.
    
    Args:
        graph: Grafo de NetworkX
        
    Returns:
        Dict con estadísticas
    """
    stats = {
        'num_nodos': graph.number_of_nodes(),
        'num_aristas': graph.number_of_edges(),
        'densidad': nx.density(graph),
        'graph_rag_disponible': GRAPH_RAG_DISPONIBLE,
        'tiene_comunidades': 'comunidades' in graph.graph,
        'tiene_resumenes': 'resumenes_comunidades' in graph.graph
    }
    
    if 'comunidades' in graph.graph:
        comunidades = graph.graph['comunidades']
        stats['num_comunidades'] = len(set(comunidades.values()))
        
    if 'metricas' in graph.graph:
        stats.update(graph.graph['metricas'])
    
    return stats
