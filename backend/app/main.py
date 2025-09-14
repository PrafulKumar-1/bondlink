from fastapi import FastAPI
from.core.database import engine, Base
from.api.endpoints import auth, users, trading, bonds, admin, watchlist, pools
from fastapi.middleware.cors import CORSMiddleware


# Create all database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="BondLink API",
    description="API for the BondLink tokenized corporate bond trading platform.",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Adjust origins as needed
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routers
app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(users.router, prefix="/users", tags=["users"])
app.include_router(trading.router, prefix="/trading", tags=["trading"])
app.include_router(bonds.router, prefix="/bonds", tags=["bonds"])
app.include_router(admin.router, prefix="/admin", tags=["admin"])
app.include_router(watchlist.router, prefix="/watchlist", tags=["watchlist"])
app.include_router(pools.router, prefix="/pools", tags=["pools"])

@app.get("/", tags=["root"])
def read_root():
    return {"message": "Welcome to the BondLink API"}