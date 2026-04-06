from openai import OpenAI
import json
import pandas as pd
from ddgs import DDGS

def web_search(query, max_results=3):
    """Fetch search results from DuckDuckGo."""
    try:
        results = DDGS().text(query, max_results=max_results)
        return "\n".join([f"- {r['title']}: {r['body']}" for r in results])
    except:
        return "Web search unavailable"

# Initialize Ollama/OpenAI local client
client = OpenAI(base_url='http://localhost:11434/v1/', api_key='ollama')

# User input
user_query = input("Ask anything: ")
model = input("Choose model (qwen2.5:1.5b, qwen3.5:4b, llama3.2:latest, gemma3:4b): ") or "qwen2.5:1.5b"

# Fetch web context
web_context = web_search(user_query, max_results=5)

# Query LLM
response = client.chat.completions.create(
    model=model,
    messages=[{
        "role": "user",
        "content": f"Web search results about '{user_query}':\n{web_context}\n\n"
                   f"Provide 3 best recommendations in JSON format:\n"
                   f"{{\"query\":\"{user_query}\",\"recommendations\":[{{\"name\":\"\",\"description\":\"\",\"why_best\":\"\",\"use_case\":\"\"}}]}}"
    }],
    max_tokens=500
)

# Parse and display
output_text = response.choices[0].message.content
try:
    data = json.loads(output_text)
    df = pd.DataFrame(data["recommendations"])
    print("\n📊 TOP 3 RECOMMENDATIONS:\n", df.to_string(index=False))
except:
    print("Raw Response:\n", output_text)