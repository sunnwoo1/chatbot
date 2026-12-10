from dotenv import load_dotenv
from openai import OpenAI
import os

load_dotenv()

client = OpenAI()

response = client.responses.create(
    model=os.environ["OPENAI_MODEL"],
    instructions="You are a helpful assistant.",
    input="Say hello in one short sentence.",
    reasoning={"effort": "none"},
    max_output_tokens=500,
    store=False,
)

print(response.output_text)
