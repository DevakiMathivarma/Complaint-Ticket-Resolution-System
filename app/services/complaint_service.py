# complaint service functions

from fastapi import HTTPException,status
from sqlalchemy.orm import Session
from app.models import Complaint,User,UserRole,ComplaintStatus
from app.schema.schema import ComplaintCreate,ComplaintUpdate


# create complaint service

def create_complaint_service(payload:ComplaintCreate,current_user:User,db:Session):
    if current_user.role!=UserRole.CUSTOMER:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="only customers can create complaints")
    complaint=Complaint(title=payload.title.strip(),description=payload.description.strip(),category=payload.category.strip(),priority=payload.priority,status=ComplaintStatus.OPEN,customer_id=current_user.id)
    db.add(complaint)
    db.commit()
    db.refresh(complaint)
    return complaint


# get all complaints service

def get_complaints_service(current_user:User,db:Session,page:int=1,limit:int=10):
    query=db.query(Complaint)
    if current_user.role==UserRole.CUSTOMER:
        query=query.filter(Complaint.customer_id==current_user.id)
    offset=(page-1)*limit
    return query.order_by(Complaint.id.desc()).offset(offset).limit(limit).all()


# get complaint by id service

def get_complaint_by_id_service(complaint_id:int,current_user:User,db:Session):
    complaint=db.query(Complaint).filter(Complaint.id==complaint_id).first()
    if not complaint:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="complaint not found")
    if current_user.role==UserRole.CUSTOMER and complaint.customer_id!=current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="access denied")
    return complaint


# update complaint service

def update_complaint_service(complaint_id:int,payload:ComplaintUpdate,current_user:User,db:Session):
    complaint=db.query(Complaint).filter(Complaint.id==complaint_id).first()
    if not complaint:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="complaint not found")

    if current_user.role==UserRole.CUSTOMER and complaint.customer_id!=current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="access denied")

    complaint.title=payload.title.strip()
    complaint.description=payload.description.strip()
    complaint.category=payload.category.strip()
    complaint.priority=payload.priority

    if current_user.role in [UserRole.ADMIN,UserRole.AGENT]:
        complaint.status=payload.status

    db.commit()
    db.refresh(complaint)
    return complaint


# delete complaint service

def delete_complaint_service(complaint_id:int,current_user:User,db:Session):
    complaint=db.query(Complaint).filter(Complaint.id==complaint_id).first()
    if not complaint:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="complaint not found")

    if current_user.role==UserRole.CUSTOMER and complaint.customer_id!=current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="access denied")

    db.delete(complaint)
    db.commit()
    return {"message":"complaint deleted successfully"}


# get complaints by status service

def get_complaints_by_status_service(status_value:ComplaintStatus,current_user:User,db:Session):
    query=db.query(Complaint).filter(Complaint.status==status_value)
    if current_user.role==UserRole.CUSTOMER:
        query=query.filter(Complaint.customer_id==current_user.id)
    return query.all()


# get complaints by priority service

def get_complaints_by_priority_service(priority_value,current_user:User,db:Session):
    query=db.query(Complaint).filter(Complaint.priority==priority_value)
    if current_user.role==UserRole.CUSTOMER:
        query=query.filter(Complaint.customer_id==current_user.id)
    return query.all()


# get customer complaints service

def get_customer_complaints_service(customer_id:int,current_user:User,db:Session):
    if current_user.role==UserRole.CUSTOMER and current_user.id!=customer_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="access denied")
    return db.query(Complaint).filter(Complaint.customer_id==customer_id).all()


# count complaints service

def complaint_statistics_service(db:Session):
    total_complaints=db.query(Complaint).count()
    open_complaints=db.query(Complaint).filter(Complaint.status==ComplaintStatus.OPEN).count()
    in_progress_complaints=db.query(Complaint).filter(Complaint.status==ComplaintStatus.IN_PROGRESS).count()
    resolved_complaints=db.query(Complaint).filter(Complaint.status==ComplaintStatus.RESOLVED).count()
    closed_complaints=db.query(Complaint).filter(Complaint.status==ComplaintStatus.CLOSED).count()
    return {"total_complaints":total_complaints,"open_complaints":open_complaints,"in_progress_complaints":in_progress_complaints,"resolved_complaints":resolved_complaints,"closed_complaints":closed_complaints}