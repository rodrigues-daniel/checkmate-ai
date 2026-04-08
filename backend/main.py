from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from backend.database.connection import init_database, close_pool
from backend.routes import questions, simulations, review


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_database()
    yield
    await close_pool()


app = FastAPI(
    title="CheckMate AI API",
    description="API para sistema de estudo reverso para concursos (modelo Cebraspe)",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(questions.router, prefix="/api", tags=["Questions"])
app.include_router(simulations.router, prefix="/api", tags=["Simulations"])
app.include_router(review.router, prefix="/api", tags=["Review"])


@app.get("/")
async def root():
    return {"message": "CheckMate AI API", "version": "1.0.0"}


@app.get("/health")
async def health_check():
    return {"status": "healthy"}
