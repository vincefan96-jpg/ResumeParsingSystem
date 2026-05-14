from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from app.api import all_routers
from app.database import Base, engine
from app.service.auth import AuthService

Base.metadata.create_all(bind=engine)

app = FastAPI(title="智能简历解析系统", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

for router in all_routers:
    app.include_router(router)

@app.get("/")
def read_root():
    return {"message": "智能简历解析系统 API"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}
