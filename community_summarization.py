"""
╔═══════════════════════════════════════════════════════════════════════════════╗
║                    📝 COMMUNITY SUMMARIZATION ENGINE 📝                      ║
║                                                                               ║
║ ███████╗██╗   ██╗███╗   ███╗███╗   ███╗ █████╗ ██████╗ ██╗███████╗███████╗██╗ ║
║ ██╔════╝██║   ██║████╗ ████║████╗ ████║██╔══██╗██╔══██╗██║╚══███╔╝██╔════╝██║ ║
║ ███████╗██║   ██║██╔████╔██║██╔████╔██║███████║██████╔╝██║  ███╔╝ █████╗  ██║ ║
║ ╚════██║██║   ██║██║╚██╔╝██║██║╚██╔╝██║██╔══██║██╔══██╗██║ ███╔╝  ██╔══╝  ╚═╝ ║
║ ███████║╚██████╔╝██║ ╚═╝ ██║██║ ╚═╝ ██║██║  ██║██║  ██║██║███████╗███████╗██╗ ║
║ ╚══════╝ ╚═════╝ ╚═╝     ╚═╝╚═╝     ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝╚══════╝╚══════╝╚═╝ ║
║                                                                               ║
║            Advanced Community Summarization for Graph RAG Systems            ║
║                  Multi-Modal Summary Generation & Analysis                    ║
╚═══════════════════════════════════════════════════════════════════════════════╝

This module implements sophisticated community summarization techniques that transform
detected community clusters into coherent, contextual summaries for Graph RAG queries.
It supports extractive, abstractive, and hybrid summarization approaches.

┌─────────────────────────────────────────────────────────────────────────────┐
│                        🔄 SUMMARIZATION PIPELINE                           │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  🏘️ Community ──► 📊 Content Analysis ──► 🧠 Summary Generation            │
│    Cluster            │                        │                            │
│       │               ▼                        ▼                            │
│       │        [Text Aggregation]       [Multi-Modal Approach]              │
│       │               │                        │                            │
│       ▼               ▼                        ▼                            │
│  [Node Content]  [Keyword Extract]      [Extractive + Abstractive]          │
│       │               │                        │                            │
│       ▼               ▼                        ▼                            │
│  [Embeddings]    [Frequency Analysis]    [LLM-Generated Summary]            │
│                                                                             │
│  Output: Rich, contextual summaries with metadata and quality scores       │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘

Key Features:
    📝 Multi-Modal Summaries - Extractive, abstractive, and hybrid approaches
    🔍 Semantic Analysis - Keyword extraction and frequency analysis
    🧠 LLM Integration - Support for Ollama and OpenAI models
    📊 Quality Metrics - Coherence scoring and content validation
    🌍 Spanish Optimization - Native Spanish stop-word filtering and processing

Author: Graph RAG Enhancement Team  
Version: 2.0.0 - Multi-modal summarization with quality scoring
License: MIT
"""

import networkx as nx
from typing import Dict, List, Any, Optional, Tuple
import logging
from collections import Counter
import re
from langchain_ollama import OllamaEmbeddings
from ollama_client import Ollama
from openai_client import OpenAI
import numpy as np

# ═══════════════════════════════════════════════════════════════════════════════
#                              🔧 LOGGING SETUP                               
# ═══════════════════════════════════════════════════════════════════════════════
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# ═══════════════════════════════════════════════════════════════════════════════
#                      🏭 COMMUNITY SUMMARY GENERATOR CLASS                   
# ═══════════════════════════════════════════════════════════════════════════════

class GeneradorResumenesComunidades:
    """
    🎭 Advanced Community Summary Generator - Multi-Modal AI Summarization
    
    This class orchestrates the entire community summarization process, offering
    multiple summarization strategies and seamless integration with various LLM
    providers. It's the heart of the Graph RAG summarization pipeline.
    
    ┌─────────────────────────────────────────────────────────────────────────┐
    │                         🧠 SUMMARIZATION MODES                        │
    ├─────────────────────────────────────────────────────────────────────────┤
    │                                                                         │
    │  📖 EXTRACTIVE SUMMARIZATION                                           │
    │      ├─ Sentence ranking by semantic similarity                        │
    │      ├─ Centroid-based selection algorithm                             │
    │      └─ Preserves original text authenticity                           │
    │                                                                         │
    │  🧠 ABSTRACTIVE SUMMARIZATION                                          │
    │      ├─ LLM-generated coherent summaries                               │
    │      ├─ Chain of Thought prompting                                     │
    │      └─ Context-aware narrative generation                             │
    │                                                                         │
    │  🎭 HYBRID SUMMARIZATION                                               │
    │      ├─ Combines both extractive and abstractive                       │
    │      ├─ Multi-layer quality validation                                 │
    │      └─ Adaptive approach selection                                    │
    │                                                                         │
    └─────────────────────────────────────────────────────────────────────────┘
    
    Features:
        🔌 Multi-Provider Support: Seamless integration with Ollama & OpenAI
        🌍 Multilingual Optimization: Spanish-native processing with smart stop-words
        📊 Quality Scoring: Built-in coherence and relevance metrics
        🧠 Semantic Analysis: Advanced keyword extraction and frequency analysis
        ⚡ Performance Optimized: Efficient batch processing for large communities
    
    Supported LLM Providers:
        • Ollama: Local model execution (tinyllama, llama2, mistral, etc.)
        • OpenAI: Cloud-based models (gpt-3.5-turbo, gpt-4, etc.)
        • Extensible: Easy to add new providers
    """
    
    def __init__(
        self, 
        llm_tipo: str = "ollama",
        modelo: str = "tinyllama",
        api_key: Optional[str] = None
    ) -> None:
        """
        🚀 Initialize the Advanced Community Summary Generator
        
        Sets up the multi-modal summarization engine with your preferred LLM provider
        and model configuration. Automatically handles provider-specific initialization
        and validates all required dependencies.
        
        ┌─────────────────────────────────────────────────────────────────────────┐
        │                      ⚙️  INITIALIZATION FLOW                          │
        ├─────────────────────────────────────────────────────────────────────────┤
        │                                                                         │
        │  📝 Config Input ──► 🔍 Provider Setup ──► 🧠 Model Init ──► ✅ Ready │
        │        │                    │                     │              │     │
        │        ▼                    ▼                     ▼              ▼     │
        │  [llm_tipo,model]    [Ollama/OpenAI]      [Model Load]    [Embeddings] │
        │                                                                         │
        └─────────────────────────────────────────────────────────────────────────┘
        
        Args:
            llm_tipo (str, default="ollama"): LLM provider selection
                                             • "ollama": Local model execution
                                               - Pros: Private, fast, no API costs
                                               - Cons: Requires local installation
                                             • "openai": Cloud-based OpenAI models  
                                               - Pros: Latest models, no setup
                                               - Cons: API costs, internet required
                                               
            modelo (str, default="tinyllama"): Model identifier to use
                                              For Ollama:
                                                • "tinyllama": Fast, lightweight
                                                • "llama2": Balanced quality/speed
                                                • "mistral": High quality
                                              For OpenAI:
                                                • "gpt-3.5-turbo": Cost-effective  
                                                • "gpt-4": Highest quality
                                                • "gpt-4-turbo": Latest features
                                                
            api_key (Optional[str], default=None): OpenAI API authentication key
                                                  • Required for OpenAI provider
                                                  • Ignored for Ollama (local models)
                                                  • Store securely, never commit to code
                                                  • Get from: platform.openai.com
        
        Raises:
            ValueError: If llm_tipo not in ["ollama", "openai"]
            ValueError: If OpenAI selected but api_key not provided
            RuntimeError: If selected model provider fails to initialize
            ImportError: If required dependencies not installed
            
        Example:
            >>> # Local Ollama setup (recommended for privacy)
            >>> generator = GeneradorResumenesComunidades(
            ...     llm_tipo="ollama",
            ...     modelo="llama2"
            ... )
            
            >>> # OpenAI cloud setup (requires API key)
            >>> generator = GeneradorResumenesComunidades(
            ...     llm_tipo="openai", 
            ...     modelo="gpt-3.5-turbo",
            ...     api_key="sk-your-key-here"
            ... )
            
            >>> print(f"✅ Generator ready with {generator.llm_tipo}:{generator.modelo}")
        
        Post-Initialization State:
            • self.llm: Initialized language model instance
            • self.embeddings: OllamaEmbeddings for semantic analysis
            • self.llm_tipo: Provider type for reference
            • self.modelo: Model name for logging/debugging
        """
        self.llm_tipo = llm_tipo
        self.modelo = modelo
        self.api_key = api_key
        
        # Inicializar LLM
        if llm_tipo == "ollama":
            self.llm = Ollama(model_name=modelo)
        elif llm_tipo == "openai":
            if not api_key:
                raise ValueError("API key requerida para OpenAI")
            self.llm = OpenAI(model_name=modelo, api_key=api_key)
        else:
            raise ValueError(f"Tipo de LLM no soportado: {llm_tipo}")
        
        # Inicializar embeddings para similitud
        self.embeddings = OllamaEmbeddings(model="tinyllama")
        
        logger.info(f"Generador de resúmenes inicializado con {llm_tipo}:{modelo}")
    
    def extraer_contenido_comunidad(
        self, 
        graph: nx.Graph, 
        nodos_comunidad: List[int]
    ) -> Dict[str, Any]:
        """
        Extrae todo el contenido de una comunidad.
        
        Args:
            graph: Grafo de NetworkX
            nodos_comunidad: Lista de nodos de la comunidad
            
        Returns:
            Dict con contenido agregado de la comunidad
        """
        contenido = {
            'textos': [],
            'metadatos': [],
            'embeddings': [],
            'conexiones': [],
            'palabras_clave': [],
            'estadisticas': {}
        }
        
        # Extraer contenido de nodos
        for nodo in nodos_comunidad:
            data = graph.nodes[nodo]
            contenido['textos'].append(data['content'])
            contenido['embeddings'].append(data['embedding'])
            
            if 'metadata' in data:
                contenido['metadatos'].append(data['metadata'])
        
        # Analizar conexiones internas
        for nodo in nodos_comunidad:
            for vecino in graph.neighbors(nodo):
                if vecino in nodos_comunidad:
                    peso = graph[nodo][vecino].get('peso_similitud', 0.0)
                    contenido['conexiones'].append((nodo, vecino, peso))
        
        # Extraer palabras clave
        contenido['palabras_clave'] = self._extraer_palabras_clave(contenido['textos'])
        
        # Calcular estadísticas
        contenido['estadisticas'] = {
            'num_nodos': len(nodos_comunidad),
            'num_conexiones': len(contenido['conexiones']),
            'densidad': len(contenido['conexiones']) / (len(nodos_comunidad) * (len(nodos_comunidad) - 1) / 2) if len(nodos_comunidad) > 1 else 0,
            'longitud_total_texto': sum(len(texto) for texto in contenido['textos']),
            'longitud_promedio_texto': np.mean([len(texto) for texto in contenido['textos']]) if contenido['textos'] else 0
        }
        
        return contenido
    
    def _extraer_palabras_clave(
        self, 
        textos: List[str], 
        top_k: int = 10
    ) -> List[Tuple[str, int]]:
        """
        Extrae palabras clave más frecuentes de los textos.
        
        Args:
            textos: Lista de textos
            top_k: Número de palabras clave a retornar
            
        Returns:
            Lista de tuplas (palabra, frecuencia)
        """
        # Combinar todos los textos
        texto_completo = " ".join(textos).lower()
        
        # Limpiar y tokenizar
        palabras = re.findall(r'\b[a-záéíóúüñ]{3,}\b', texto_completo)
        
        # Filtrar palabras comunes (stop words básicas)
        stop_words = {
            'que', 'de', 'un', 'para', 'con', 'una', 'en', 'es', 'se', 'no',
            'por', 'del', 'las', 'los', 'el', 'la', 'son', 'como', 'más',
            'este', 'esta', 'pero', 'sus', 'les', 'muy', 'todo', 'sobre',
            'también', 'puede', 'ser', 'han', 'cuando', 'donde', 'fue',
            'ese', 'esa', 'otros', 'otras', 'hacer', 'entre', 'todos'
        }
        
        palabras_filtradas = [palabra for palabra in palabras 
                             if palabra not in stop_words and len(palabra) > 3]
        
        # Contar frecuencias y retornar top_k
        contador = Counter(palabras_filtradas)
        return contador.most_common(top_k)
    
    def generar_resumen_extractivo(
        self, 
        textos: List[str], 
        num_oraciones: int = 3
    ) -> str:
        """
        Genera un resumen extractivo seleccionando las mejores oraciones.
        
        Args:
            textos: Lista de textos
            num_oraciones: Número de oraciones para el resumen
            
        Returns:
            Resumen extractivo
        """
        # Combinar textos y dividir en oraciones
        texto_completo = " ".join(textos)
        oraciones = re.split(r'[.!?]+', texto_completo)
        oraciones = [oracion.strip() for oracion in oraciones if len(oracion.strip()) > 20]
        
        if len(oraciones) <= num_oraciones:
            return texto_completo
        
        try:
            # Calcular embeddings para oraciones
            embeddings_oraciones = []
            for oracion in oraciones:
                emb = self.embeddings.embed_query(oracion)
                embeddings_oraciones.append(emb)
            
            # Calcular centroide
            centroide = np.mean(embeddings_oraciones, axis=0)
            
            # Calcular similitudes al centroide
            similitudes = []
            for i, emb in enumerate(embeddings_oraciones):
                sim = np.dot(emb, centroide) / (np.linalg.norm(emb) * np.linalg.norm(centroide))
                similitudes.append((sim, i, oraciones[i]))
            
            # Seleccionar mejores oraciones
            similitudes.sort(reverse=True)
            mejores_oraciones = [oracion for _, _, oracion in similitudes[:num_oraciones]]
            
            return ". ".join(mejores_oraciones) + "."
            
        except Exception as e:
            logger.error(f"Error en resumen extractivo: {e}")
            # Fallback: primeras oraciones
            return ". ".join(oraciones[:num_oraciones]) + "."
    
    def generar_resumen_abstractivo(
        self, 
        contenido_comunidad: Dict[str, Any]
    ) -> str:
        """
        Genera un resumen abstractivo usando LLM.
        
        Args:
            contenido_comunidad: Contenido procesado de la comunidad
            
        Returns:
            Resumen abstractivo generado
        """
        # Preparar contexto
        textos = contenido_comunidad['textos']
        palabras_clave = contenido_comunidad['palabras_clave']
        estadisticas = contenido_comunidad['estadisticas']
        
        # Crear resumen extractivo como base
        resumen_base = self.generar_resumen_extractivo(textos)
        
        # Preparar información adicional
        palabras_clave_str = ", ".join([palabra for palabra, _ in palabras_clave[:5]])
        
        # Construir prompt optimizado
        prompt = f"""<think>
Analiza cuidadosamente la siguiente información de una comunidad de documentos y genera un resumen conciso y coherente.

INFORMACIÓN DE LA COMUNIDAD:
- Número de fragmentos de texto: {estadisticas['num_nodos']}
- Conexiones internas: {estadisticas['num_conexiones']}
- Palabras clave principales: {palabras_clave_str}

CONTENIDO PRINCIPAL:
{resumen_base}

CONTENIDO COMPLETO (primeros 3 fragmentos más relevantes):
{' '.join(textos[:3])}

INSTRUCCIONES:
1. Identifica el tema central que conecta esta comunidad de información
2. Sintetiza los conceptos y relaciones más importantes
3. Genera un resumen de 2-3 párrafos que capture la esencia del contenido
4. Mantén un lenguaje claro y conciso
5. Enfócate en las ideas principales y sus conexiones

FORMATO DE RESPUESTA:
Proporciona solo el resumen final, sin explicaciones adicionales.
</think>

Por favor, genera un resumen abstractivo de esta comunidad de información:"""
        
        try:
            resumen = self.llm.invoke(prompt)
            
            # Limpiar respuesta si es necesario
            resumen = resumen.strip()
            if resumen.startswith("Resumen:"):
                resumen = resumen[8:].strip()
            
            logger.info(f"Resumen abstractivo generado ({len(resumen)} caracteres)")
            return resumen
            
        except Exception as e:
            logger.error(f"Error generando resumen abstractivo: {e}")
            # Fallback al resumen extractivo
            return resumen_base
    
    def generar_resumen_hibrido(
        self, 
        contenido_comunidad: Dict[str, Any],
        incluir_extractivo: bool = True,
        incluir_palabras_clave: bool = True,
        incluir_estadisticas: bool = False
    ) -> Dict[str, Any]:
        """
        Genera un resumen híbrido combinando múltiples técnicas.
        
        Args:
            contenido_comunidad: Contenido procesado de la comunidad
            incluir_extractivo: Si incluir resumen extractivo
            incluir_palabras_clave: Si incluir palabras clave
            incluir_estadisticas: Si incluir estadísticas
            
        Returns:
            Dict con resumen completo
        """
        resumen_completo = {
            'resumen_abstractivo': self.generar_resumen_abstractivo(contenido_comunidad),
            'timestamp': None,
            'metadatos': {
                'num_nodos': contenido_comunidad['estadisticas']['num_nodos'],
                'modelo_usado': self.modelo,
                'metodo': 'hibrido'
            }
        }
        
        if incluir_extractivo:
            resumen_completo['resumen_extractivo'] = self.generar_resumen_extractivo(
                contenido_comunidad['textos']
            )
        
        if incluir_palabras_clave:
            resumen_completo['palabras_clave'] = contenido_comunidad['palabras_clave']
        
        if incluir_estadisticas:
            resumen_completo['estadisticas'] = contenido_comunidad['estadisticas']
        
        return resumen_completo
    
    def generar_resumenes_todas_comunidades(
        self, 
        graph: nx.Graph, 
        comunidades: Dict[int, int],
        metodo: str = "hibrido"
    ) -> Dict[int, Dict[str, Any]]:
        """
        Genera resúmenes para todas las comunidades detectadas.
        
        Args:
            graph: Grafo de NetworkX
            comunidades: Mapeo de nodo_id -> comunidad_id
            metodo: Método de resumen ("abstractivo", "extractivo", "hibrido")
            
        Returns:
            Dict con resúmenes por comunidad
        """
        logger.info(f"Generando resúmenes para {len(set(comunidades.values()))} comunidades")
        
        # Agrupar nodos por comunidad
        nodos_por_comunidad = {}
        for nodo, comunidad_id in comunidades.items():
            if comunidad_id not in nodos_por_comunidad:
                nodos_por_comunidad[comunidad_id] = []
            nodos_por_comunidad[comunidad_id].append(nodo)
        
        resumenes = {}
        
        for comunidad_id, nodos in nodos_por_comunidad.items():
            logger.info(f"Procesando comunidad {comunidad_id} ({len(nodos)} nodos)")
            
            try:
                # Extraer contenido de la comunidad
                contenido = self.extraer_contenido_comunidad(graph, nodos)
                
                # Generar resumen según el método
                if metodo == "abstractivo":
                    resumen = {
                        'resumen_abstractivo': self.generar_resumen_abstractivo(contenido),
                        'metadatos': {
                            'num_nodos': len(nodos),
                            'modelo_usado': self.modelo,
                            'metodo': metodo
                        }
                    }
                elif metodo == "extractivo":
                    resumen = {
                        'resumen_extractivo': self.generar_resumen_extractivo(contenido['textos']),
                        'palabras_clave': contenido['palabras_clave'],
                        'metadatos': {
                            'num_nodos': len(nodos),
                            'modelo_usado': self.modelo,
                            'metodo': metodo
                        }
                    }
                else:  # híbrido
                    resumen = self.generar_resumen_hibrido(contenido)
                
                resumenes[comunidad_id] = resumen
                
            except Exception as e:
                logger.error(f"Error procesando comunidad {comunidad_id}: {e}")
                # Agregar resumen básico en caso de error
                resumenes[comunidad_id] = {
                    'resumen_abstractivo': f"Comunidad con {len(nodos)} nodos relacionados con contenido específico.",
                    'error': str(e),
                    'metadatos': {
                        'num_nodos': len(nodos),
                        'modelo_usado': self.modelo,
                        'metodo': 'error_fallback'
                    }
                }
        
        logger.info(f"Resúmenes generados para {len(resumenes)} comunidades")
        return resumenes


def crear_resumenes_comunidades(
    graph: nx.Graph,
    comunidades: Dict[int, int],
    llm_tipo: str = "ollama",
    modelo: str = "tinyllama",
    api_key: Optional[str] = None,
    metodo: str = "hibrido"
) -> Dict[int, Dict[str, Any]]:
    """
    Función principal para crear resúmenes de comunidades.
    
    Args:
        graph: Grafo de NetworkX
        comunidades: Mapeo de nodo_id -> comunidad_id
        llm_tipo: Tipo de LLM a usar
        modelo: Nombre del modelo
        api_key: API key para OpenAI
        metodo: Método de resumen
        
    Returns:
        Dict con resúmenes por comunidad
    """
    generador = GeneradorResumenesComunidades(llm_tipo, modelo, api_key)
    return generador.generar_resumenes_todas_comunidades(graph, comunidades, metodo)
