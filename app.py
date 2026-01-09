
from fastapi import FastAPI
from routes import router as api_router
from database import engine, Base
from redis_client import connect_redis, close_redis

Base.metadata.create_all(bind=engine)

app = FastAPI(title="SaaS API Gateway")

@app.on_event("startup")
async def startup():
    connect_redis()

@app.on_event("shutdown")
async def shutdown():
    close_redis()

app.include_router(api_router)
