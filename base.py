
"""
╔═══════════════════════════════════════════════════════════════════════════════╗
║                            🤖 GRAG BASE MODULE 🤖                            ║
║                                                                               ║
║    ██████╗  ██████╗  █████╗  ██████╗     ██████╗  █████╗ ███████╗███████╗    ║
║   ██╔════╝ ██╔══██╗██╔══██╗██╔════╝     ██╔══██╗██╔══██╗██╔════╝██╔════╝    ║
║   ██║  ███╗██████╔╝███████║██║  ███╗    ██████╔╝███████║███████╗█████╗      ║
║   ██║   ██║██╔══██╗██╔══██║██║   ██║    ██╔══██╗██╔══██║╚════██║██╔══╝      ║
║   ╚██████╔╝██║  ██║██║  ██║╚██████╔╝    ██████╔╝██║  ██║███████║███████╗    ║
║    ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝ ╚═════╝     ╚═════╝ ╚═╝  ╚═╝╚══════╝╚══════╝    ║
║                                                                               ║
║                       Abstract Base Classes for LLM                          ║
║                        Integration & Graph RAG System                         ║
╚═══════════════════════════════════════════════════════════════════════════════╝

This module defines the abstract base class architecture for Large Language Model
integration within the Graph RAG (Retrieval Augmented Generation) system.

┌─────────────────────────────────────────────────────────────────────────────┐
│                              🏗️  ARCHITECTURE                              │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐                   │
│    │    LLM      │    │   Ollama    │    │   OpenAI    │                   │
│    │ (Abstract)  │◄───│ Concrete    │    │ Concrete    │                   │
│    │   Base      │    │Implementation│    │Implementation│                  │
│    └─────────────┘    └─────────────┘    └─────────────┘                   │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘

Author: Graph RAG Enhancement Team
Version: 2.0.0
License: MIT
"""

from abc import ABC, abstractmethod
from typing import Optional


class LLM(ABC):
    """
    🎯 Abstract Base Class for Large Language Model Integration
    
    This class defines the contract that all LLM implementations must follow
    to ensure consistent behavior across different model providers.
    
    ┌─────────────────────────────────────────────────────────────────────────┐
    │                           🔧 INTERFACE DESIGN                          │
    ├─────────────────────────────────────────────────────────────────────────┤
    │                                                                         │
    │  ┌─────────────┐                                                        │
    │  │  __init__   │ ──► Initialize model with name & optional API key     │
    │  └─────────────┘                                                        │
    │           │                                                             │
    │           ▼                                                             │
    │  ┌─────────────┐                                                        │
    │  │   invoke    │ ──► Process prompt and return response                 │
    │  └─────────────┘                                                        │
    │                                                                         │
    └─────────────────────────────────────────────────────────────────────────┘
    
    Implementing classes:
        - OllamaLLM: Local model execution via Ollama
        - OpenAILLM: Cloud-based GPT models via OpenAI API
    """
    
    @abstractmethod
    def __init__(self, model_name: str, api_key: Optional[str] = None) -> None:
        """
        🚀 Initialize the Large Language Model
        
        Args:
            model_name (str): Name/identifier of the model to use
                             Examples: "llama2", "gpt-3.5-turbo", "claude-2"
            api_key (Optional[str]): API authentication key for cloud providers
                                   Required for OpenAI, optional for local models
        
        Raises:
            ValueError: If model_name is invalid or API key is required but missing
            ConnectionError: If unable to connect to model provider
        """
        pass

    @abstractmethod
    def invoke(self, prompt: str) -> str:
        """
        💭 Generate response from the language model
        
        This method processes the input prompt through the language model
        and returns the generated response. Implementation should handle
        error cases gracefully and provide meaningful error messages.
        
        Args:
            prompt (str): Input text prompt to process
                         Should be well-formatted and include necessary context
        
        Returns:
            str: Generated response from the language model
                 Clean, formatted text ready for consumption
        
        Raises:
            RuntimeError: If model execution fails
            ValueError: If prompt is empty or malformed
            ConnectionError: If unable to reach model provider
            
        Example:
            >>> llm = SomeLLMImplementation("gpt-3.5-turbo")
            >>> response = llm.invoke("What is Graph RAG?")
            >>> print(response)
            "Graph RAG is a retrieval augmented generation approach..."
        """
        pass


# ═══════════════════════════════════════════════════════════════════════════════
#                                🎨 ASCII ART FOOTER
# ═══════════════════════════════════════════════════════════════════════════════
"""
                    🌟 GRAPH RAG SYSTEM ARCHITECTURE 🌟
                    
        ┌───────────────────────────────────────────────────────────┐
        │  📊 Knowledge Graph    🔍 Semantic Search    🤖 LLM Gen   │
        └───────────────────────────────────────────────────────────┘
                                     │
                               Powered by ♥️
"""
