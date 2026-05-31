from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import init_db
from app.routers import questions, knowledge_points, papers


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Auto Exam Paper Generation System", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(questions.router, prefix="/api/questions", tags=["Questions"])
app.include_router(knowledge_points.router, prefix="/api/knowledge-points", tags=["Knowledge Points"])
app.include_router(papers.router, prefix="/api/papers", tags=["Papers"])


@app.get("/api/health")
def health_check():
    return {"status": "ok"}
