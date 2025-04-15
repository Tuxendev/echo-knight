import logging
import os

import httpx
from ollama import AsyncClient


class AI:
    def __init__(self):
        self.client = AsyncClient(host=os.getenv('AI_HOST') ,
                                  headers={'Content-Type': 'application/json'}
                                  )
        self.model = os.getenv('AI_MODEL')
        self.system_prompt = os.getenv('AI_SYSPROMPT')

    async def ai_query(self , user_message: object) -> str | None:
        """runs AI query to local LLM server"""
        messages = [{'role': 'system' , 'content': self.system_prompt} , {'role': 'user' , 'content': user_message}]
        try:
            response = await self.client.chat(
                model=self.model ,
                messages=messages ,
                stream=False
            )
            return response.message.content
        except httpx.HTTPStatusError as e:
            logging.error(f'HTTP error: {e.response.status_code} - {e.response.text}')
            return
        except httpx.RequestError as e:
            logging.error(f'Network error: {e}')
            return
        except Exception as e:
            logging.error(f'Unexpected error has occurred: {e}')
            return
