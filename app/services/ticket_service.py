# ticket service functions

import logging
from datetime import datetime
from fastapi import HTTPException,status
from sqlalchemy.orm import Session
from app.models import User,Ticket,Complaint,Resolution,TicketHistory,UserRole,ComplaintStatus


# logger

logger=logging.getLogger(__name__)


# assign ticket to agent

def assign_ticket_service(ticket_id:int,agent_id:int,current_user:User,db:Session):
    if current_user.role!=UserRole.ADMIN:
        logger.warning(f"unauthorized ticket assignment attempt by user {current_user.id}")
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="only admin can assign tickets")
    complaint=db.query(Complaint).filter(Complaint.id==ticket_id).first()
    if not complaint:
        logger.error(f"complaint {ticket_id} not found")
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="complaint not found")
    if complaint.status==ComplaintStatus.CLOSED:
        logger.warning(f"closed complaint {ticket_id} reassignment attempt")
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="closed tickets cannot be reassigned")
    agent=db.query(User).filter(User.id==agent_id,User.role==UserRole.AGENT).first()
    if not agent:
        logger.error(f"agent {agent_id} not found")
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="agent not found")
    ticket=db.query(Ticket).filter(Ticket.complaint_id==complaint.id).first()
    if ticket:
        if complaint.status==ComplaintStatus.CLOSED:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="closed tickets cannot be reassigned")
        old_agent=ticket.agent_id
        ticket.agent_id=agent.id
        ticket.assigned_at=datetime.utcnow()
        logger.info(f"ticket {ticket.id} reassigned from agent {old_agent} to agent {agent.id}")
    else:
        ticket=Ticket(complaint_id=complaint.id,agent_id=agent.id,assigned_at=datetime.utcnow())
        db.add(ticket)
        logger.info(f"ticket created for complaint {complaint.id} and assigned to agent {agent.id}")
    if complaint.status==ComplaintStatus.OPEN:
        complaint.status=ComplaintStatus.IN_PROGRESS
    history=TicketHistory(ticket=ticket,action="Ticket Assigned",performed_by=current_user.id,remarks=f"assigned to agent {agent.id}")
    db.add(history)
    db.commit()
    db.refresh(ticket)
    logger.info(f"ticket assignment completed for complaint {complaint.id}")
    return ticket


# get agent tickets

def get_agent_tickets_service(agent_id:int,current_user:User,db:Session,page:int=1,limit:int=10):
    agent=db.query(User).filter(User.id==agent_id,User.role==UserRole.AGENT).first()
    if not agent:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="agent not found")
    if current_user.role==UserRole.AGENT and current_user.id!=agent_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="agents can only view assigned tickets")
    offset=(page-1)*limit
    return db.query(Ticket).filter(Ticket.agent_id==agent_id).offset(offset).limit(limit).all()


# get ticket by id

def get_ticket_by_id_service(ticket_id:int,current_user:User,db:Session):
    ticket=db.query(Ticket).filter(Ticket.id==ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="ticket not found")
    if current_user.role==UserRole.AGENT and ticket.agent_id!=current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="access denied")
    if current_user.role==UserRole.CUSTOMER and ticket.complaint.customer_id!=current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="access denied")
    return ticket


# get all tickets with filters and pagination

def get_tickets_service(current_user:User,db:Session,status_filter:str=None,priority_filter:str=None,assigned_to:int=None,page:int=1,limit:int=10):
    query=db.query(Ticket).join(Complaint)
    if current_user.role==UserRole.AGENT:
        query=query.filter(Ticket.agent_id==current_user.id)
    if current_user.role==UserRole.CUSTOMER:
        query=query.filter(Complaint.customer_id==current_user.id)
    if status_filter:
        query=query.filter(Complaint.status==status_filter)
    if priority_filter:
        query=query.filter(Complaint.priority==priority_filter)
    if assigned_to:
        query=query.filter(Ticket.agent_id==assigned_to)
    offset=(page-1)*limit
    return query.order_by(Ticket.id.desc()).offset(offset).limit(limit).all()


# update ticket status

def update_ticket_status_service(ticket_id:int,status_value:ComplaintStatus,current_user:User,db:Session):
    ticket=db.query(Ticket).filter(Ticket.id==ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="ticket not found")
    if current_user.role==UserRole.AGENT and ticket.agent_id!=current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="access denied")
    ticket.complaint.status=status_value
    history=TicketHistory(ticket_id=ticket.id,action=f"Status Changed To {status_value.value}",performed_by=current_user.id,remarks=f"ticket status updated to {status_value.value}")
    db.add(history)
    db.commit()
    db.refresh(ticket)
    logger.info(f"ticket {ticket.id} status changed to {status_value.value}")
    return ticket


# add resolution

def add_resolution_service(ticket_id:int,resolution_note:str,current_user:User,db:Session):
    ticket=db.query(Ticket).filter(Ticket.id==ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="ticket not found")
    if current_user.role==UserRole.AGENT and ticket.agent_id!=current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="access denied")
    if ticket.complaint.status==ComplaintStatus.CLOSED:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="closed ticket cannot be resolved")
    resolution=Resolution(ticket_id=ticket.id,resolution_note=resolution_note,resolved_by=current_user.id,resolved_at=datetime.utcnow())
    db.add(resolution)
    ticket.complaint.status=ComplaintStatus.RESOLVED
    history=TicketHistory(ticket_id=ticket.id,action="Ticket Resolved",performed_by=current_user.id,remarks=resolution_note)
    db.add(history)
    db.commit()
    db.refresh(resolution)
    logger.info(f"ticket {ticket.id} resolved by user {current_user.id}")
    return resolution


# close ticket

def close_ticket_service(ticket_id:int,current_user:User,db:Session):
    ticket=db.query(Ticket).filter(Ticket.id==ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="ticket not found")
    if current_user.role!=UserRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="only admin can close tickets")
    ticket.complaint.status=ComplaintStatus.CLOSED
    history=TicketHistory(ticket_id=ticket.id,action="Ticket Closed",performed_by=current_user.id,remarks="ticket closed by admin")
    db.add(history)
    db.commit()
    logger.info(f"ticket {ticket.id} closed by admin {current_user.id}")
    return {"message":"ticket closed successfully"}


# ticket history

def get_ticket_history_service(ticket_id:int,current_user:User,db:Session):
    ticket=db.query(Ticket).filter(Ticket.id==ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="ticket not found")
    if current_user.role==UserRole.AGENT and ticket.agent_id!=current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="access denied")
    if current_user.role==UserRole.CUSTOMER and ticket.complaint.customer_id!=current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="access denied")
    return db.query(TicketHistory).filter(TicketHistory.ticket_id==ticket_id).order_by(TicketHistory.created_at.desc()).all()


# ticket statistics

def ticket_statistics_service(db:Session):
    total_tickets=db.query(Ticket).count()
    assigned_tickets=db.query(Ticket).filter(Ticket.agent_id.isnot(None)).count()
    open_tickets=db.query(Complaint).filter(Complaint.status==ComplaintStatus.OPEN).count()
    in_progress_tickets=db.query(Complaint).filter(Complaint.status==ComplaintStatus.IN_PROGRESS).count()
    resolved_tickets=db.query(Complaint).filter(Complaint.status==ComplaintStatus.RESOLVED).count()
    closed_tickets=db.query(Complaint).filter(Complaint.status==ComplaintStatus.CLOSED).count()
    return {"total_tickets":total_tickets,"assigned_tickets":assigned_tickets,"open_tickets":open_tickets,"in_progress_tickets":in_progress_tickets,"resolved_tickets":resolved_tickets,"closed_tickets":closed_tickets}