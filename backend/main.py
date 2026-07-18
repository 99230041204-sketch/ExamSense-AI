from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.database.connection import init_db
from backend.pipeline.scheduler import start_scheduler, stop_scheduler

from backend.api.pipeline import router as pipeline_router
from backend.api.users import router as users_router
from backend.api.feed import router as feed_router
from backend.api.revision import router as revision_router
from backend.api.tutor import router as tutor_router
from backend.api.quiz import router as quiz_router
from backend.api.bookmarks import router as bookmarks_router
from backend.api.notifications import router as notifications_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    start_scheduler()
    yield
    stop_scheduler()


app = FastAPI(title="ExamSense AI", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(pipeline_router)
app.include_router(users_router)
app.include_router(feed_router)
app.include_router(revision_router)
app.include_router(tutor_router)
app.include_router(quiz_router)
app.include_router(bookmarks_router)
app.include_router(notifications_router)


@app.get("/")
def root():
    return {"status": "running"}