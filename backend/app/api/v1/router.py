from fastapi import APIRouter
from app.api.v1.chat import router as chat_router
from app.api.v1.auth import router as auth_router
from app.api.v1.trips import router as trips_router
from app.api.v1.weather import router as weather_router
from app.api.v1.routes import router as routes_router
from app.api.v1.risk import router as risk_router
from app.api.v1.graph import router as graph_router
from app.api.v1.itinerary import router as itinerary_router
from app.api.v1.emergency import router as emergency_router
from app.api.v1.reports import router as reports_router
from app.api.v1.agents import router as agents_router
router = APIRouter()

# Authentication endpoints
router.include_router(auth_router)

# Trip management endpoints
router.include_router(trips_router)

router.include_router(weather_router)

router.include_router(routes_router)

router.include_router(risk_router)

router.include_router(graph_router)

router.include_router(itinerary_router)

router.include_router(emergency_router)

router.include_router(reports_router)

router.include_router(agents_router)

router.include_router(chat_router)

@router.get("/health")
def health_check():
    return {"status": "healthy"}


@router.get("/status")
def application_status():
    return {
        "application": "WINTERWISE",
        "status": "running",
    }