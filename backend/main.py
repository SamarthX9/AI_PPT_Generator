from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers.ppt_router import router as ppt_router

app = FastAPI(title="AI PPT Generator", version="1.0.0")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this properly later
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(ppt_router)

@app.get("/")
async def root():
    return {"message": "AI PPT Generator API is running!"}