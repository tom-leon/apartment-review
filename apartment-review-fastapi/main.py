import logging

from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.sessions import SessionMiddleware
from admin import add_admin
from body_limit import BodyLimit
from config import cors_origins, session_https_only, session_secret
from database import SessionLocal, get_db  # noqa: F401 (tests swap get_db)
from rate_limit import limit_requests
from routers import apartments, auth, features, reviews

logger = logging.getLogger(__name__)

# No /docs or /openapi.json: they would hand a spammer the list of every address here.
app = FastAPI(openapi_url=None, dependencies=[Depends(limit_requests)])

# Before CORS so CORS stays outermost: the last middleware added wraps all the rest.
app.add_middleware(
    SessionMiddleware,
    secret_key=session_secret,
    https_only=session_https_only,
    same_site="lax",
)
app.add_middleware(BodyLimit)
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(apartments.router)
app.include_router(auth.router)
app.include_router(features.router)
app.include_router(reviews.router)

admin = add_admin(app, SessionLocal)


@app.get("/")
async def health_check():
    """Health check endpoint to verify the API is running."""
    return {"status": "healthy", "message": "API is running"}
