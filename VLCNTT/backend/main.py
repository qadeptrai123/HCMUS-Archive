from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from firebase_utils import cred, firebase_admin, db


# FastAPI app
app = FastAPI()

# CORS setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import routers
from apis.auth import router as auth_router
from apis.setting import router as setting_router
from apis.statistics import router as statistics_router
# from api.dashboard import router as dashboard_router
# from api.history import router as history_router

app.include_router(auth_router, prefix="/auth")
app.include_router(setting_router, prefix="/settings")
app.include_router(statistics_router, prefix="/statistics")
# app.include_router(dashboard_router, prefix="/dashboard")
# app.include_router(history_router, prefix="/history")

# Run with: uvicorn main:app --reload
