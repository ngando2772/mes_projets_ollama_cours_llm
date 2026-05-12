import json, requests, os
from fastapi import FastAPI, HTTPException, Form
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3"

@app.get("/")
async def serve_homepage():
    return FileResponse(os.path.join("static", "index.html"))

@app.post("/generate")
async def resume_text(sujet: str = Form(...), style: str = Form(...)):
    headers = {"Content-Type": "application/json"}
    try:
        prompt = f"rédiger en français un article de blog détaillé sur le sujet {sujet} avec un style {style}"
        response = requests.post(
            OLLAMA_URL,
            json={"model": MODEL_NAME, "prompt": prompt, "stream": False},
            headers=headers
        )

        print("Ollama Response :", response.text)

        response_data = response.text.strip()
        try:
            json_response = json.loads(response_data)
        except json.JSONDecodeError:
            raise HTTPException(status_code=500, detail=f"Invalid JSON depuis Ollama {response_data}")

        generer_contenu = json_response.get("response", "contenu n'est pas généré")
        return {"content": generer_contenu}

    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=500, detail=f"requete de ollama est faible {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
