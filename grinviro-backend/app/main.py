# app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import create_tables
from app.routes import user_routes, boq_routes, dashboard_routes, item_approval_routes, pbj_routes

app = FastAPI(title="Grinviro PBJ System")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    create_tables()

app.include_router(user_routes.router)
app.include_router(boq_routes.router)
app.include_router(dashboard_routes.router)
app.include_router(item_approval_routes.router)
app.include_router(pbj_routes.router)

@app.get("/")
def root():
    return {"message": "✅ Grinviro PBJ API is running!"}
