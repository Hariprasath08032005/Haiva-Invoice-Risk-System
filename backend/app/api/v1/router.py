"""API v1 router aggregating all endpoint modules."""

from fastapi import APIRouter

from app.api.v1.endpoints import haiva, investigations, invoices, suppliers

api_v1_router = APIRouter()

api_v1_router.include_router(suppliers.router, prefix="/suppliers", tags=["suppliers"])
api_v1_router.include_router(invoices.router, prefix="/invoices", tags=["invoices"])
api_v1_router.include_router(
    investigations.router, prefix="/investigations", tags=["investigations"]
)
api_v1_router.include_router(haiva.router, prefix="/haiva", tags=["haiva"])
