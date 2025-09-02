from base import LLM
import openai as openai_lib

class OpenAI(LLM):
    def __init__(self, model_name: str, api_key: str):
        self.model_name = model_name
        self.client = openai_lib.OpenAI(api_key=api_key)

    def invoke(self, prompt: str):
        chat_completion = self.client.chat.completions.create(
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            model=self.model_name,
        )
        return chat_completion.choices[0].message.content
