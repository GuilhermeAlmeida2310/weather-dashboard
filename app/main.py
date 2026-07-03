from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from .api import limiter, router
from .config import settings
from .database import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    # No manual validation call needed here: `settings` is a pydantic-settings
    # object that already validated itself the moment the `app.config` module
    # was first imported (see the `from .api import ...` line above, which
    # pulls in config.py transitively). If OPENWEATHER_API_KEY were missing
    # or a placeholder, the process would have crashed on import, before
    # even reaching this point.
    init_db()
    yield


app = FastAPI(
    title="Weather Dashboard",
    description="FastAPI backend that fetches weather from OpenWeather and keeps a local search history.",
    version="1.1.0",
    lifespan=lifespan,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    # No cookies or auth headers are used by this API, so credentials don't
    # need to cross origins. Keeping this False narrows what a malicious
    # origin (even one on the allowed list) could ever do to a user's session.
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)

app.include_router(router)
