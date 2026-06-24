# complaint routes

from fastapi import APIRouter,Depends,Query,status
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import User,ComplaintStatus,PriorityEnum
from app.schema.schema import ComplaintCreate,ComplaintUpdate,ComplaintResponse
from app.services.complaint_service import create_complaint_service,get_complaints_service,get_complaint_by_id_service,update_complaint_service,delete_complaint_service,get_complaints_by_status_service,get_complaints_by_priority_service,get_customer_complaints_service,complaint_statistics_service
from app.utils.auth import get_current_user

router=APIRouter(prefix="/complaints",tags=["Complaints"])


# create complaint

@router.post("/",response_model=ComplaintResponse,status_code=status.HTTP_201_CREATED)
def create_complaint(payload:ComplaintCreate,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    return create_complaint_service(payload,current_user,db)


# get all complaints

@router.get("/",response_model=list[ComplaintResponse],status_code=status.HTTP_200_OK)
def get_complaints(page:int=Query(1,ge=1),limit:int=Query(10,ge=1,le=100),db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    return get_complaints_service(current_user,db,page,limit)


# get complaint by id

@router.get("/{complaint_id}",response_model=ComplaintResponse,status_code=status.HTTP_200_OK)
def get_complaint(complaint_id:int,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    return get_complaint_by_id_service(complaint_id,current_user,db)


# update complaint

@router.put("/{complaint_id}",response_model=ComplaintResponse,status_code=status.HTTP_200_OK)
def update_complaint(complaint_id:int,payload:ComplaintUpdate,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    return update_complaint_service(complaint_id,payload,current_user,db)


# delete complaint

@router.delete("/{complaint_id}",response_model=dict,status_code=status.HTTP_200_OK)
def delete_complaint(complaint_id:int,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    return delete_complaint_service(complaint_id,current_user,db)


# get complaints by status

@router.get("/status/{status_value}",response_model=list[ComplaintResponse],status_code=status.HTTP_200_OK)
def get_complaints_by_status(status_value:ComplaintStatus,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    return get_complaints_by_status_service(status_value,current_user,db)


# get complaints by priority

@router.get("/priority/{priority_value}",response_model=list[ComplaintResponse],status_code=status.HTTP_200_OK)
def get_complaints_by_priority(priority_value:PriorityEnum,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    return get_complaints_by_priority_service(priority_value,current_user,db)


# get customer complaints

@router.get("/customer/{customer_id}",response_model=list[ComplaintResponse],status_code=status.HTTP_200_OK)
def get_customer_complaints(customer_id:int,db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    return get_customer_complaints_service(customer_id,current_user,db)


# complaint statistics

@router.get("/statistics/summary",response_model=dict,status_code=status.HTTP_200_OK)
def complaint_statistics(db:Session=Depends(get_db),current_user:User=Depends(get_current_user)):
    return complaint_statistics_service(db)