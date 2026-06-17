import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import get_settings
from app.routes.chat import router as chat_router
from app.routes.documents import router as documents_router


def configure_logging(level: str) -> None:
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    configure_logging(settings.log_level)
    logging.getLogger(__name__).info("RAG SaaS backend starting")
    yield


app = FastAPI(title="RAG SaaS", version="1.0.0", lifespan=lifespan)


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Return JSON on 500 so the React client can parse errors (not plain 'Internal Server Error')."""
    logging.getLogger(__name__).exception("Unhandled error on %s %s", request.method, request.url.path)
    msg = str(exc).strip() or type(exc).__name__
    return JSONResponse(status_code=500, content={"detail": msg})


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(documents_router, prefix="/users")
app.include_router(chat_router, prefix="/users")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
