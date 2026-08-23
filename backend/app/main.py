from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.config import API_VERSION

app = FastAPI(
    title="CacheLab API",
    description="Deterministic cache algorithm simulator and workload analyzer.",
    version=API_VERSION,
)

# Local dev only: Vite falls back to 5174/5175/... when 5173 is taken, so
# match any localhost port rather than hardcoding one. Tighten this before
# deploying anywhere that isn't localhost.
app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"^http://(localhost|127\.0\.0\.1):\d+$",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)
