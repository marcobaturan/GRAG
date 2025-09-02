
from base import LLM
import ollama

class Ollama(LLM):
    def __init__(self, model_name: str, api_key: str = None):
        self.model_name = model_name
        self.client = ollama.Client()

    def invoke(self, prompt: str):
        response = self.client.chat(
            model=self.model_name,
            messages=[{'role': 'user', 'content': prompt}]
        )
        return response['message']['content']
