from fastapi import FastAPI

app = FastAPI(title="Wildlife Decision Support api")

@app.get("/health")
def health():
    return {"status": "ok"}