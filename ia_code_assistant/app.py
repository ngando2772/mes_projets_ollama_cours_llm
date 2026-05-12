from fastapi import FastAPI, HTTPException, Form
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import requests, json , os

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "codellama"

@app.get("/")
async def serve_homapage():
    return FileResponse(os.path.join("static", "index.html"))

@app.post("/generate_code")
async def generate_code(prompt: str = Form(...), mode: str = Form(...)):
    headers = {"Content-Type": "application/json"}

    if mode == "generate":
        pull_prompt = f"rédiger un extrait de code {prompt} et bien documenté. "
    elif mode == "debug":
        pull_prompt = f"débuguer et corrige le code suivant: \n{prompt}"
    else:
        raise HTTPException(status_code=400, detail="Invalid mode selected")
    
    try:
        response = requests.post(
            OLLAMA_URL,
            json={"model": MODEL_NAME, "prompt": pull_prompt, "stream": False},
            headers=headers
        )

        print("Ollama Response :", response.text)

        response_data = response.text.strip()
        try:
            json_response = json.loads(response_data)
        except json.JSONDecodeError:
            raise HTTPException(status_code=500, detail=f"Invalid JSON depuis Ollama {response_data}")

        generate_code = json_response.get("response", "code n'est pas généré")
        return {"code": generate_code}

    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=500, detail=f"requete de ollama est faible {str(e)}")
    
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)