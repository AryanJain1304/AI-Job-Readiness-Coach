import requests
import json

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "llama3.2"

def ollama_query(prompt, model=MODEL):
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False
    }

    try:
        response = requests.post(OLLAMA_URL, data=json.dumps(payload))
        response.raise_for_status()
        data = response.json()

        if "response" in data:
            return data["response"]
        elif "error" in data:
            return f"❌ Ollama Error: {data['error']}"
        else:
            return f"❌ Unexpected Ollama response: {data}"

    except requests.exceptions.ConnectionError:
        return "❌ Could not connect to Ollama. Make sure 'ollama serve' is running."
    except Exception as e:
        return f"❌ Unexpected error: {e}"

def ollama_stream(prompt, model=MODEL):
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": True
    }

    try:
        with requests.post(OLLAMA_URL, json=payload, stream=True) as response:
            response.raise_for_status()
            for line in response.iter_lines():
                if line:
                    data = json.loads(line.decode("utf-8"))
                    if "response" in data:
                        yield data["response"]
    except Exception as e:
        yield f"\n❌ Streaming Error: {e}"