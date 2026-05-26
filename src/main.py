import uvicorn
from fastapi import FastAPI
from fastapi.responses import RedirectResponse

from src.api.endpoints import router
from src.database.connection import bootstrap_db

app = FastAPI(
    title="Judicial Rulings Parser",
    description="Сервис извлечения и хранения судебных решений",
    version="2.0.0",
)

app.include_router(router)


@app.on_event("startup")
def startup():
    bootstrap_db()


@app.get("/", include_in_schema=False)
def home():
    return RedirectResponse(url="/docs")


if __name__ == "__main__":
    bootstrap_db()
    uvicorn.run("src.main:app", host="0.0.0.0", port=8000, reload=True)
