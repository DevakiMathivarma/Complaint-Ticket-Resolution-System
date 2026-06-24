# report routes

from fastapi import APIRouter,Depends,status,BackgroundTasks
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import User
from app.utils.auth import get_current_user
from app.services.report_service import get_overdue_tickets_service,get_sla_compliance_service,get_dashboard_report_service,get_agent_workload_report_service

router=APIRouter(prefix="/reports",tags=["Reports"])


# overdue tickets report

@router.get("/overdue-tickets",response_model=dict,status_code=status.HTTP_200_OK)
def get_overdue_tickets(background_tasks:BackgroundTasks,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    return get_overdue_tickets_service(current_user=current_user,db=db,background_tasks=background_tasks)


# sla compliance report

@router.get("/sla-compliance",response_model=dict,status_code=status.HTTP_200_OK)
def get_sla_compliance(background_tasks:BackgroundTasks,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    return get_sla_compliance_service(current_user=current_user,db=db,background_tasks=background_tasks)


# dashboard summary report

@router.get("/dashboard",response_model=dict,status_code=status.HTTP_200_OK)
def get_dashboard_report(db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    return get_dashboard_report_service(current_user=current_user,db=db)


# agent workload report

@router.get("/agent-workload",response_model=list[dict],status_code=status.HTTP_200_OK)
def get_agent_workload(db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    return get_agent_workload_report_service(current_user=current_user,db=db)