"""
Motor de consultas avanzado para Graph RAG.
Implementa GraphRAGQueryEngine que usa resúmenes de comunidades y verificación de respuestas.
"""

import networkx as nx
import numpy as np
from typing import Dict, List, Any, Optional, Tuple
import logging
from langchain_ollama import OllamaEmbeddings
from ollama_client import Ollama
from openai_client import OpenAI
import re
from collections import defaultdict

logger = logging.getLogger(__name__)


class GraphRAGQueryEngine:
    """
    Motor de consultas avanzado para Graph RAG que utiliza resúmenes de comunidades.
    """
    
    def __init__(
        self,
        graph: nx.Graph,
        comunidades: Dict[int, int],
        resumenes_comunidades: Dict[int, Dict[str, Any]],
        llm_tipo: str = "ollama",
        modelo: str = "tinyllama",
        api_key: Optional[str] = None,
        top_k_comunidades: int = 3,
        umbral_relevancia: float = 0.1
    ):
        """
        Inicializa el motor de consultas Graph RAG.
        
        Args:
            graph: Grafo de conocimiento
            comunidades: Mapeo de nodo_id -> comunidad_id
            resumenes_comunidades: Resúmenes de cada comunidad
            llm_tipo: Tipo de LLM ("ollama" o "openai")
            modelo: Nombre del modelo
            api_key: API key para OpenAI
            top_k_comunidades: Número máximo de comunidades a considerar
            umbral_relevancia: Umbral mínimo de relevancia para incluir una comunidad
        """
        self.graph = graph
        self.comunidades = comunidades
        self.resumenes_comunidades = resumenes_comunidades
        self.top_k_comunidades = top_k_comunidades
        self.umbral_relevancia = umbral_relevancia
        
        # Inicializar LLM
        if llm_tipo == "ollama":
            self.llm = Ollama(model_name=modelo)
        elif llm_tipo == "openai":
            if not api_key:
                raise ValueError("API key requerida para OpenAI")
            self.llm = OpenAI(model_name=modelo, api_key=api_key)
        else:
            raise ValueError(f"Tipo de LLM no soportado: {llm_tipo}")
        
        # Inicializar embeddings
        self.embeddings = OllamaEmbeddings(model="tinyllama")
        
        # Crear índice de embeddings de resúmenes
        self._crear_indice_resumenes()
        
        logger.info(f"GraphRAGQueryEngine inicializado:")
        logger.info(f"  - Comunidades: {len(self.resumenes_comunidades)}")
        logger.info(f"  - Nodos: {self.graph.number_of_nodes()}")
        logger.info(f"  - LLM: {llm_tipo}:{modelo}")
    
    def _crear_indice_resumenes(self):
        """Crea índice de embeddings de resúmenes para búsqueda rápida."""
        self.embeddings_resumenes = {}
        
        logger.info("Creando índice de embeddings de resúmenes...")
        
        for comunidad_id, resumen_data in self.resumenes_comunidades.items():
            try:
                # Usar resumen abstractivo si está disponible, sino extractivo
                texto_resumen = resumen_data.get('resumen_abstractivo', 
                                                resumen_data.get('resumen_extractivo', ''))
                
                if texto_resumen:
                    embedding = self.embeddings.embed_query(texto_resumen)
                    self.embeddings_resumenes[comunidad_id] = {
                        'embedding': embedding,
                        'texto': texto_resumen,
                        'metadatos': resumen_data.get('metadatos', {})
                    }
                    
            except Exception as e:
                logger.error(f"Error creando embedding para comunidad {comunidad_id}: {e}")
        
        logger.info(f"Índice creado para {len(self.embeddings_resumenes)} comunidades")
    
    def _calcular_relevancia_comunidades(self, consulta: str) -> List[Tuple[int, float, str]]:
        """
        Calcula la relevancia de cada comunidad respecto a una consulta.
        
        Args:
            consulta: Consulta del usuario
            
        Returns:
            Lista de tuplas (comunidad_id, relevancia, resumen)
        """
        try:
            # Generar embedding de la consulta
            embedding_consulta = self.embeddings.embed_query(consulta)
            
            relevancias = []
            
            for comunidad_id, data in self.embeddings_resumenes.items():
                # Calcular similitud coseno
                embedding_resumen = data['embedding']
                similitud = np.dot(embedding_consulta, embedding_resumen) / (
                    np.linalg.norm(embedding_consulta) * np.linalg.norm(embedding_resumen)
                )
                
                relevancias.append((comunidad_id, float(similitud), data['texto']))
            
            # Ordenar por relevancia descendente
            relevancias.sort(key=lambda x: x[1], reverse=True)
            
            # Filtrar por umbral de relevancia
            relevancias_filtradas = [
                (cid, rel, texto) for cid, rel, texto in relevancias 
                if rel >= self.umbral_relevancia
            ]
            
            logger.info(f"Comunidades relevantes encontradas: {len(relevancias_filtradas)} de {len(relevancias)}")
            
            return relevancias_filtradas[:self.top_k_comunidades]
            
        except Exception as e:
            logger.error(f"Error calculando relevancia: {e}")
            return []
    
    def _expandir_contexto_nodos(
        self, 
        comunidades_relevantes: List[int], 
        max_nodos_adicionales: int = 5
    ) -> List[str]:
        """
        Expande el contexto incluyendo nodos específicos de las comunidades relevantes.
        
        Args:
            comunidades_relevantes: Lista de IDs de comunidades relevantes
            max_nodos_adicionales: Máximo número de nodos adicionales a incluir
            
        Returns:
            Lista de contenidos de nodos adicionales
        """
        contenidos_adicionales = []
        
        for comunidad_id in comunidades_relevantes:
            # Obtener nodos de la comunidad
            nodos_comunidad = [nodo for nodo, com in self.comunidades.items() 
                             if com == comunidad_id]
            
            # Tomar una muestra de nodos (los mejor conectados)
            if len(nodos_comunidad) > max_nodos_adicionales:
                # Ordenar por grado (centralidad) y tomar los mejores
                nodos_ordenados = sorted(nodos_comunidad, 
                                       key=lambda n: self.graph.degree(n), 
                                       reverse=True)
                nodos_muestra = nodos_ordenados[:max_nodos_adicionales]
            else:
                nodos_muestra = nodos_comunidad
            
            # Extraer contenido
            for nodo in nodos_muestra:
                contenido = self.graph.nodes[nodo]['content']
                if contenido not in contenidos_adicionales:
                    contenidos_adicionales.append(contenido)
        
        return contenidos_adicionales
    
    def _generar_prompt_contextual(
        self, 
        consulta: str, 
        comunidades_relevantes: List[Tuple[int, float, str]],
        contenidos_adicionales: List[str]
    ) -> str:
        """
        Genera un prompt contextual optimizado para la consulta.
        
        Args:
            consulta: Consulta del usuario
            comunidades_relevantes: Comunidades relevantes con resúmenes
            contenidos_adicionales: Contenidos adicionales de nodos específicos
            
        Returns:
            Prompt optimizado
        """
        # Construir contexto de resúmenes de comunidades
        contexto_comunidades = []
        for i, (com_id, relevancia, resumen) in enumerate(comunidades_relevantes, 1):
            contexto_comunidades.append(
                f"COMUNIDAD {i} (relevancia: {relevancia:.3f}):\n{resumen}\n"
            )
        
        # Construir contexto detallado
        contexto_detallado = []
        if contenidos_adicionales:
            for i, contenido in enumerate(contenidos_adicionales[:3], 1):
                contexto_detallado.append(f"DETALLE {i}:\n{contenido[:500]}...\n")
        
        # Construir prompt con Chain of Thought
        prompt = f"""<think>
Analiza cuidadosamente la siguiente consulta y el contexto proporcionado para generar una respuesta precisa y completa.

CONSULTA DEL USUARIO:
{consulta}

CONTEXTO DE COMUNIDADES RELEVANTES:
{''.join(contexto_comunidades)}

CONTEXTO DETALLADO ADICIONAL:
{''.join(contexto_detallado)}

INSTRUCCIONES DE RAZONAMIENTO:
1. Identifica los conceptos clave de la consulta
2. Relaciona estos conceptos con la información de las comunidades
3. Sintetiza la información de múltiples fuentes si es necesario
4. Asegúrate de que la respuesta esté fundamentada en el contexto proporcionado
5. Si la información no es suficiente para responder completamente, indícalo claramente

FORMATO DE RESPUESTA:
- Proporciona una respuesta directa y clara
- Incluye detalles específicos del contexto cuando sea relevante
- Mantén un tono profesional y objetivo
- Si hay incertidumbre, exprésala apropiadamente
</think>

Basándose en la información de las comunidades de conocimiento, responde la siguiente pregunta:

Pregunta: {consulta}

Contexto disponible:"""
        
        return prompt
    
    def _verificar_respuesta(
        self, 
        consulta: str, 
        respuesta: str, 
        contexto_usado: List[str]
    ) -> Dict[str, Any]:
        """
        Verifica la calidad y precisión de la respuesta generada.
        
        Args:
            consulta: Consulta original
            respuesta: Respuesta generada
            contexto_usado: Contexto utilizado para generar la respuesta
            
        Returns:
            Dict con métricas de verificación
        """
        verificacion = {
            'puntuacion_confianza': 0.0,
            'factual_grounding': False,
            'completitud': 0.0,
            'coherencia': 0.0,
            'advertencias': []
        }
        
        try:
            # Verificar grounding factual básico
            # Buscar si elementos de la respuesta aparecen en el contexto
            palabras_respuesta = set(re.findall(r'\b\w{4,}\b', respuesta.lower()))
            palabras_contexto = set()
            
            for texto in contexto_usado:
                palabras_contexto.update(re.findall(r'\b\w{4,}\b', texto.lower()))
            
            # Calcular overlap de palabras
            overlap = len(palabras_respuesta.intersection(palabras_contexto))
            total_palabras = len(palabras_respuesta)
            
            if total_palabras > 0:
                verificacion['factual_grounding'] = overlap / total_palabras > 0.3
                verificacion['completitud'] = min(overlap / total_palabras, 1.0)
            
            # Verificar coherencia básica (longitud y estructura)
            if len(respuesta.split()) >= 10:
                verificacion['coherencia'] = 0.8
            elif len(respuesta.split()) >= 5:
                verificacion['coherencia'] = 0.6
            else:
                verificacion['coherencia'] = 0.3
                verificacion['advertencias'].append("Respuesta muy breve")
            
            # Calcular puntuación de confianza general
            verificacion['puntuacion_confianza'] = (
                verificacion['completitud'] * 0.4 +
                verificacion['coherencia'] * 0.3 +
                (1.0 if verificacion['factual_grounding'] else 0.0) * 0.3
            )
            
            # Agregar advertencias específicas
            if verificacion['puntuacion_confianza'] < 0.5:
                verificacion['advertencias'].append("Confianza baja en la respuesta")
            
            if not verificacion['factual_grounding']:
                verificacion['advertencias'].append("Posible desconexión con el contexto")
            
        except Exception as e:
            logger.error(f"Error en verificación: {e}")
            verificacion['advertencias'].append(f"Error en verificación: {str(e)}")
        
        return verificacion
    
    def query(
        self, 
        consulta: str, 
        incluir_verificacion: bool = True,
        incluir_contexto_detallado: bool = True
    ) -> Dict[str, Any]:
        """
        Procesa una consulta usando el motor Graph RAG avanzado.
        
        Args:
            consulta: Consulta del usuario
            incluir_verificacion: Si incluir verificación de respuesta
            incluir_contexto_detallado: Si incluir contexto detallado de nodos
            
        Returns:
            Dict con respuesta y metadata completa
        """
        logger.info(f"Procesando consulta: {consulta[:100]}...")
        
        try:
            # 1. Encontrar comunidades relevantes
            comunidades_relevantes = self._calcular_relevancia_comunidades(consulta)
            
            if not comunidades_relevantes:
                return {
                    'respuesta': "No se encontró información relevante para responder a tu consulta.",
                    'confianza': 0.0,
                    'comunidades_usadas': [],
                    'verificacion': {'advertencias': ['Sin comunidades relevantes']},
                    'contexto_usado': []
                }
            
            # 2. Expandir contexto con nodos específicos
            contexto_adicional = []
            if incluir_contexto_detallado:
                ids_comunidades = [cid for cid, _, _ in comunidades_relevantes]
                contexto_adicional = self._expandir_contexto_nodos(ids_comunidades)
            
            # 3. Generar prompt contextual
            prompt = self._generar_prompt_contextual(
                consulta, comunidades_relevantes, contexto_adicional
            )
            
            # 4. Generar respuesta
            respuesta = self.llm.invoke(prompt)
            
            # 5. Preparar contexto usado para verificación
            contexto_usado = [resumen for _, _, resumen in comunidades_relevantes] + contexto_adicional
            
            # 6. Verificar respuesta
            verificacion = {}
            if incluir_verificacion:
                verificacion = self._verificar_respuesta(consulta, respuesta, contexto_usado)
            
            # 7. Preparar respuesta completa
            resultado = {
                'respuesta': respuesta.strip(),
                'confianza': verificacion.get('puntuacion_confianza', 0.0),
                'comunidades_usadas': [
                    {
                        'id': cid,
                        'relevancia': rel,
                        'resumen_preview': resumen[:200] + "..." if len(resumen) > 200 else resumen
                    }
                    for cid, rel, resumen in comunidades_relevantes
                ],
                'verificacion': verificacion,
                'contexto_usado': len(contexto_usado),
                'metadata': {
                    'num_comunidades_evaluadas': len(self.embeddings_resumenes),
                    'num_comunidades_usadas': len(comunidades_relevantes),
                    'contexto_detallado_incluido': incluir_contexto_detallado,
                    'verificacion_incluida': incluir_verificacion
                }
            }
            
            logger.info(f"Consulta procesada exitosamente (confianza: {resultado['confianza']:.2f})")
            return resultado
            
        except Exception as e:
            logger.error(f"Error procesando consulta: {e}")
            return {
                'respuesta': f"Error procesando la consulta: {str(e)}",
                'confianza': 0.0,
                'comunidades_usadas': [],
                'verificacion': {'error': str(e)},
                'contexto_usado': 0
            }
    
    def obtener_estadisticas(self) -> Dict[str, Any]:
        """
        Obtiene estadísticas del motor de consultas.
        
        Returns:
            Dict con estadísticas del sistema
        """
        return {
            'num_comunidades': len(self.resumenes_comunidades),
            'num_nodos_grafo': self.graph.number_of_nodes(),
            'num_aristas_grafo': self.graph.number_of_edges(),
            'densidad_grafo': nx.density(self.graph),
            'componentes_conexas': nx.number_connected_components(self.graph),
            'comunidades_con_embedding': len(self.embeddings_resumenes),
            'top_k_configurado': self.top_k_comunidades,
            'umbral_relevancia': self.umbral_relevancia
        }
