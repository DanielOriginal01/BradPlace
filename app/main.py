from fastapi import FastAPI
from app.routes import auth, espaces, reservations, users
from app.models.models import Base
from app.database import engine
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI(
    title="API Location d'Espaces",
    description="API pour la location d'espaces événementiels",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # URL de votre frontend Next.js
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Créer les tables
Base.metadata.create_all(bind=engine)

# Inclure les routes
app.include_router(auth.router)
app.include_router(espaces.router)
app.include_router(reservations.router)
app.include_router(users.router)

@app.get("/")
def read_root():
    return {"message": "API Location d'Espaces - En ligne"}