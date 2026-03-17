from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.chiefboard import router as chiefboard_router


def create_app() -> FastAPI:
    app = FastAPI(title="Auto Chief AI OS")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(chiefboard_router, prefix="/api/chiefboard", tags=["chiefboard"])

    @app.get("/api/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()

