# app/api/v1/__init__.py
from fastapi import APIRouter
from app.api.v1 import (
    product_selection,
    listing,
    prediction,
    advertising,
    reviews,
    inventory,
    supply_chain,
    dashboard,
    agent,
)

v1_router = APIRouter(prefix="/api/v1")
v1_router.include_router(product_selection.router)
v1_router.include_router(listing.router)
v1_router.include_router(prediction.router)
v1_router.include_router(advertising.router)
v1_router.include_router(reviews.router)
v1_router.include_router(inventory.router)
v1_router.include_router(supply_chain.router)
v1_router.include_router(dashboard.router)
v1_router.include_router(agent.router)
