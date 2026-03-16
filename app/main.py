from fastapi import FastAPI

from app.api.routes import chat, health, ingestion


def create_app() -> FastAPI:
    app = FastAPI(
        title="DIRISA Backend",
        version="0.1.0",
        description="Backend API for DIRISA knowledge ingestion and chat.",
    )
    app.include_router(health.router)
    app.include_router(ingestion.router)
    app.include_router(chat.router)
    return app


app = create_app()
