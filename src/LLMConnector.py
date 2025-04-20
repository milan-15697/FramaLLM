from openai import OpenAI
from dotenv import load_dotenv
import os

class LLMConnector:
  client = None
  def __init__(self):
    load_dotenv()
    print("Using " + os.getenv("MODEL") + " for this session")
    self.client = OpenAI(
      base_url="https://openrouter.ai/api/v1",
      api_key=os.getenv("LLM_KEY"),
    )

  def call_LLM(self, prompt):
    return self.client.chat.completions.create(
      model=os.getenv("MODEL"),
      messages=[
        {
          "role": "user",
          "content": prompt
        }
      ]
    )

if __name__ == "__main__" :
  OpenRouterObj = LLMConnector()
  prompt = """What is Life? One Word answer only"""
  response = OpenRouterObj.call_LLM(prompt)
  print(response)
  print(response.usage.total_tokens)
  print(response.choices[0].message.content)
