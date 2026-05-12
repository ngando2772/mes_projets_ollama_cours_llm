from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import requests, os

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "mistral"

class TextRequest(BaseModel):
    text: str

@app.get("/")
def serve_homepage():
    return FileResponse(os.path.join("static", "index.html"))

@app.post("/resume")
def resume_text(request: TextRequest):
    try:
        response = requests.post(
            OLLAMA_URL,
            json={"model": MODEL_NAME, "prompt": f"Résumé ceci : {request.text}", "stream": False},
        )
        response.raise_for_status()
        data = response.json()
        return {"summary": data.get("response", "Résumé non disponible")}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
