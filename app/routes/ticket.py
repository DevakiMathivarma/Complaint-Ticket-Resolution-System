# ticket routes

from fastapi import APIRouter,Depends,Query,status
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import User,ComplaintStatus
from app.schema.schema import TicketResponse,ResolutionCreate,ResolutionResponse,TicketHistoryResponse
from app.services.ticket_service import assign_ticket_service,get_agent_tickets_service,get_ticket_by_id_service,get_tickets_service,update_ticket_status_service,add_resolution_service,close_ticket_service,get_ticket_history_service,ticket_statistics_service
from app.utils.auth import get_current_user

router=APIRouter(prefix="/tickets",tags=["Tickets"])


# assign ticket to agent

@router.post("/{ticket_id}/assign/{agent_id}",response_model=TicketResponse,status_code=status.HTTP_200_OK)
def assign_ticket(ticket_id:int,agent_id:int,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    return assign_ticket_service(ticket_id,agent_id,current_user,db)


# get all tickets with filters and pagination

@router.get("/",response_model=list[TicketResponse],status_code=status.HTTP_200_OK)
def get_tickets(status_filter:str|None=Query(None,alias="status"),priority_filter:str|None=Query(None,alias="priority"),assigned_to:int|None=Query(None),page:int=Query(1,ge=1),limit:int=Query(10,ge=1,le=100),db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    return get_tickets_service(current_user,db,status_filter,priority_filter,assigned_to,page,limit)


# get ticket by id

@router.get("/{ticket_id}",response_model=TicketResponse,status_code=status.HTTP_200_OK)
def get_ticket(ticket_id:int,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    return get_ticket_by_id_service(ticket_id,current_user,db)


# get tickets assigned to agent

@router.get("/agent/{agent_id}",response_model=list[TicketResponse],status_code=status.HTTP_200_OK)
def get_agent_tickets(agent_id:int,page:int=Query(1,ge=1),limit:int=Query(10,ge=1,le=100),db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    return get_agent_tickets_service(agent_id,current_user,db,page,limit)


# update ticket status

@router.put("/{ticket_id}/status",response_model=TicketResponse,status_code=status.HTTP_200_OK)
def update_ticket_status(ticket_id:int,status_value:ComplaintStatus,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    return update_ticket_status_service(ticket_id,status_value,current_user,db)


# add resolution

@router.post("/{ticket_id}/resolution",response_model=ResolutionResponse,status_code=status.HTTP_201_CREATED)
def add_resolution(ticket_id:int,payload:ResolutionCreate,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    return add_resolution_service(ticket_id,payload.resolution_note,current_user,db)


# get ticket history

@router.get("/{ticket_id}/history",response_model=list[TicketHistoryResponse],status_code=status.HTTP_200_OK)
def get_ticket_history(ticket_id:int,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    return get_ticket_history_service(ticket_id,current_user,db)


# close ticket

@router.put("/{ticket_id}/close",response_model=dict,status_code=status.HTTP_200_OK)
def close_ticket(ticket_id:int,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    return close_ticket_service(ticket_id,current_user,db)


# ticket statistics

@router.get("/statistics/summary",response_model=dict,status_code=status.HTTP_200_OK)
def ticket_statistics(db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    return ticket_statistics_service(db)