from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from core.api.routes.predictions import router as predictions_router

def create_app() -> FastAPI:
    app = FastAPI()

    # Enable CORS for frontend development
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173", "http://localhost:3000"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/health")
    def health():
        return {"status" : "Ok"}

    app.include_router(predictions_router)
    
    return app

