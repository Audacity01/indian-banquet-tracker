from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from database import engine, Base
from routes import vendors, events, bids, costs, analytics
from config import APP_HOST, APP_PORT

# Create all tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Indian Banquet Tracker API",
    description="API for managing Indian banquet events, vendors, biddings, and costs",
    version="1.0.0",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(vendors.router)
app.include_router(events.router)
app.include_router(bids.router)
app.include_router(costs.router)
app.include_router(analytics.router)


@app.get("/")
def root():
    return {"message": "Indian Banquet Tracker API is running"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=APP_HOST, port=APP_PORT, reload=True)
