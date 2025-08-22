#!/usr/bin/env python3
"""
Simple test API server to verify frontend API path fixes
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Test API Server", debug=True)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000", "http://localhost:3001", 
        "http://127.0.0.1:3000", "http://127.0.0.1:3001",
        "http://localhost:8000", "http://127.0.0.1:8000"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def log_requests(request, call_next):
    logger.info(f"Request: {request.method} {request.url}")
    response = await call_next(request)
    logger.info(f"Response: {response.status_code}")
    return response

@app.get("/")
async def root():
    return {"message": "Test API Server is running"}

@app.get("/api/analysis/dashboard")
async def get_dashboard_metrics():
    """Test endpoint that returns mock dashboard metrics matching the TypeScript interface"""
    return {
        "totalCancelledSims": 247,
        "totalActiveNotLinked": 156,
        "totalProviderOnly": 89,
        "totalTechToolOnly": 67,
        "potentialMonthlySavings": 14820.0,
        "lastImportDate": "2025-07-15T10:30:00Z",
        "monthlyTrend": [
            {"month": "Jan", "cancelledSims": 180, "savings": 9000},
            {"month": "Feb", "cancelledSims": 195, "savings": 9750},
            {"month": "Mar", "cancelledSims": 210, "savings": 10500},
            {"month": "Apr", "cancelledSims": 225, "savings": 11250},
            {"month": "May", "cancelledSims": 235, "savings": 11750},
            {"month": "Jun", "cancelledSims": 240, "savings": 12000},
            {"month": "Jul", "cancelledSims": 247, "savings": 12350}
        ]
    }

@app.get("/api/analysis/activity")
async def get_dashboard_activity():
    """Test endpoint for dashboard activity"""
    return [
        {
            "id": 1,
            "type": "import",
            "description": "Vodacom SDR data imported successfully",
            "timestamp": "2025-07-15T09:30:00Z",
            "status": "completed"
        },
        {
            "id": 2,
            "type": "analysis",
            "description": "TechTool vs Provider analysis completed",
            "timestamp": "2025-07-15T09:15:00Z",
            "status": "completed"
        },
        {
            "id": 3,
            "type": "export",
            "description": "Monthly report exported to Excel",
            "timestamp": "2025-07-15T08:45:00Z",
            "status": "completed"
        }
    ]

@app.get("/api/auth/me")
async def get_current_user():
    """Get current user info - mock endpoint to prevent AuthContext errors"""
    return {
        "id": 1,
        "username": "testuser",
        "email": "test@example.com",
        "role": "ADMIN",
        "first_name": "Test",
        "last_name": "User",
        "is_active": True,
        "created_at": "2024-01-01T00:00:00Z",
        "updated_at": "2024-01-01T00:00:00Z"
    }

if __name__ == "__main__":
    print("🚀 Starting Test API Server...")
    print("📊 Dashboard metrics endpoint: http://localhost:8000/api/analysis/dashboard")
    print("🌐 CORS enabled for localhost:3000 and localhost:3001")
    print("🔍 Testing endpoints:")
    print("   - GET http://localhost:8000/")
    print("   - GET http://localhost:8000/api/analysis/dashboard")
    print("   - GET http://localhost:8000/api/analysis/activity")
    try:
        uvicorn.run(app, host="127.0.0.1", port=8000, log_level="info")
    except Exception as e:
        print(f"❌ Failed to start server: {e}")
        import traceback
        traceback.print_exc()
