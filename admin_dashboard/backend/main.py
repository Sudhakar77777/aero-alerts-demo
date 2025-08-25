# admin_dashboard/backend/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api import endpoints
from contextlib import asynccontextmanager
from logger import logger


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Admin dashboard backend starting up...")
    yield
    logger.info("Admin dashboard backend shutting down...")

# Start server
app = FastAPI(title="AeroAlert Admin Dashboard API", lifespan=lifespan)

# Allow frontend (React) access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Replace with actual origin in prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(endpoints.router)
