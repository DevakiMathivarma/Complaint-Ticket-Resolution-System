# main application

from fastapi import FastAPI

from app.routes.auth import router as auth_router
from app.routes.complaint import router as complaint_router
from app.routes.ticket import router as ticket_router
from app.routes.report import router as report_router

from app.middleware.cors import add_cors_middleware
from app.utils.logger import logger
from app.services.auth_service import create_default_admin_service
from app.db import SessionLocal


app=FastAPI(
    title="Complaint & Ticket Resolution System",
    description="Customer Complaint Management System",
    version="1.0.0"
)


# cors

add_cors_middleware(app)


# startup event

@app.on_event("startup")
def startup_event():
    logger.info("application started")
    db=SessionLocal()
    try:
        create_default_admin_service(db)
        logger.info("default admin checked")
    except Exception as e:
        logger.error(f"startup error : {str(e)}")
    finally:
        db.close()


# shutdown event

@app.on_event("shutdown")
def shutdown_event():
    logger.info("application stopped")


# root endpoint

@app.get("/",tags=["Home"])
def home():
    return {
        "message":"Complaint & Ticket Resolution System",
        "docs":"/docs",
        "redoc":"/redoc"
    }


# health check

@app.get("/health",tags=["Health"])
def health_check():
    return {
        "status":"healthy"
    }


# routers

app.include_router(auth_router)
app.include_router(complaint_router)
app.include_router(ticket_router)
app.include_router(report_router)