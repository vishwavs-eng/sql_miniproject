from fastapi import FastAPI

from src.routers import customers, webhooks

app = FastAPI(
    title="Customer Management API",
    version="1.0.0",
    description="Customer CRUD API with API-key authentication and signed webhooks.",
)

app.include_router(customers.router)
app.include_router(webhooks.router)


@app.get("/health", tags=["health"])
def health_check():
    return {"status": "healthy"}
