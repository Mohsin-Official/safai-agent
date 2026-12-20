
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.reports import router as reports_router
from app.api.tracking import router as tracking_router
from app.api.admin import router as admin_router
from app.api.dashboard import router as dashboard_router
from app.api.hotspots import router as hotspots_router
from app.api.verification import router as verification_router
from app.api.complaint_intelligence import router as complaint_intelligence_router
from app.api.sanitation_memory import router as sanitation_memory_router
from app.api.work_orders import router as work_orders_router
from app.api.predictive_alerts import router as predictive_alerts_router
from app.api.auth import router as auth_router

app = FastAPI(
    title="Safai Agent API",
    description="AI-Powered Cleanliness Management System",
    version="1.0.0"
)

# Allow frontend to communicate with backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Development only
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register API routers
app.include_router(reports_router, prefix="/api")
app.include_router(tracking_router, prefix="/api")
app.include_router(admin_router, prefix="/api")
app.include_router(dashboard_router, prefix="/api")
app.include_router(hotspots_router, prefix="/api")
app.include_router(verification_router, prefix="/api")
app.include_router(complaint_intelligence_router, prefix="/api")
app.include_router(sanitation_memory_router, prefix="/api")
app.include_router(work_orders_router)
app.include_router(predictive_alerts_router)
app.include_router(auth_router, prefix="/api")


@app.get("/")
def home():
    return {
        "message": "Welcome to Safai Agent API",
        "status": "running"
    }


@app.get("/api/health")
def health_check():
    return {
        "success": True,
        "service": "Safai Agent",
        "status": "healthy"
    }
