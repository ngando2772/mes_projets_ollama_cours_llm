from fastapi import FastAPI, HTTPException, Form
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
import requests, os, json

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "deepseek-r1"

@app.get("/")
async def serve_homepage():
    return FileResponse(os.path.join("static","index.html"))

@app.post("/correcteur")
async def correcteur_texte(texte: str = Form(...)):
    headers = {"Content-Type": "application/json"}

    prompt = f""""
    Tu es un assistant spécialisé dans la correction d’orthographe et de grammaire en français. 
    Ton rôle est de :
    1. Identifier toutes les fautes d’orthographe, de conjugaison, de grammaire et de ponctuation.
    2. Proposer une version corrigée du texte, fluide et naturelle.
    3. Expliquer brièvement les corrections importantes (par exemple : accord sujet/verbe, usage du participe passé, homophones etc...).

    Texte à corriger :\n{texte}
    """

    try:
        response = requests.post(
            OLLAMA_URL,
            json={"model": MODEL_NAME, "prompt": prompt, "stream": False},
            headers=headers
        )
        print("response ollama", response.text)

        response_data = response.text.strip()
        try:
            json_response = json.loads(response_data)
        except json.JSONDecodeError:
            raise HTTPException(status_code=500, detail=f"Invalid JSON depuis Ollama {response_data}")

        correction_texte = json_response.get("response","correction est échouée")
        return {"correction":correction_texte}
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=500, detail=f"requete de ollama est faible {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)