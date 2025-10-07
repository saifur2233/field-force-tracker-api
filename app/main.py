from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import Base, engine
from .routers import employees, locations

app = FastAPI(title="FieldForce Tracker API", version="0.1.0")

# Create tables on startup (simple dev approach; use Alembic for real migrations later)
@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)

# CORS (allow everything in dev)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"status": "ok"}

app.include_router(employees.router)
app.include_router(locations.router)
