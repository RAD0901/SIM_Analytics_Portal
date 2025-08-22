"""
API v1 Router
"""

from app.api.endpoints import admin, analysis, auth, dashboard, import_data, reports, standard_rates
from fastapi import APIRouter

api_router = APIRouter()

# Include all endpoint routers
api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["Dashboard"])
api_router.include_router(import_data.router, prefix="/import", tags=["Data Import"])
api_router.include_router(analysis.router, prefix="/analysis", tags=["Analysis"])
api_router.include_router(reports.router, prefix="/reports", tags=["Reports"])
api_router.include_router(admin.router, prefix="/admin", tags=["Administration"])
api_router.include_router(standard_rates.router, prefix="/admin/standard-rates", tags=["Standard Rates"])
