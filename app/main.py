"""FastAPI application entry point."""
from contextlib import asynccontextmanager

from fastapi import FastAPI

from .database import Base, engine
from .routers import auth, expenses


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Create tables on startup. For real schema changes, use a migration tool (Alembic).
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Expense Tracker API",
    description="A REST API for tracking personal expenses, with JWT authentication.",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(auth.router)
app.include_router(expenses.router)


@app.get("/health", tags=["meta"])
def health():
    return {"status": "ok"}
