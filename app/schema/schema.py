from datetime import datetime
from typing import Optional
from pydantic import BaseModel,EmailStr,Field,field_validator,ConfigDict
from app.models import UserRole,PriorityEnum,ComplaintStatus


# auth schemas

class UserRegister(BaseModel):
    name:str=Field(...,min_length=2,max_length=100)
    email:EmailStr
    password:str=Field(...,min_length=6,max_length=100)

    @field_validator("name")
    @classmethod
    def validate_name(cls,v):
        if not v or not v.strip():
            raise ValueError("name cannot be empty")
        return v.strip()


class UserLogin(BaseModel):
    email:EmailStr
    password:str


class Token(BaseModel):
    access_token:str
    token_type:str="bearer"


class UserResponse(BaseModel):
    id:int
    name:str
    email:EmailStr
    role:UserRole
    created_at:datetime

    model_config=ConfigDict(from_attributes=True)


# complaint schemas

class ComplaintBase(BaseModel):
    title:str=Field(...,max_length=255)
    description:str
    category:str=Field(...,min_length=2,max_length=100)
    priority:PriorityEnum

    @field_validator("title")
    @classmethod
    def validate_title(cls,v):
        if not v or not v.strip():
            raise ValueError("title cannot be empty")
        return v.strip()

    @field_validator("description")
    @classmethod
    def validate_description(cls,v):
        if not v or not v.strip():
            raise ValueError("description cannot be empty")
        return v.strip()


class ComplaintCreate(ComplaintBase):
    pass


class ComplaintUpdate(ComplaintBase):
    status:ComplaintStatus


class ComplaintResponse(BaseModel):
    id:int
    title:str
    description:str
    category:str
    priority:PriorityEnum
    status:ComplaintStatus
    customer_id:int
    created_at:datetime
    updated_at:datetime

    model_config=ConfigDict(from_attributes=True)


# ticket schemas

class TicketAssign(BaseModel):
    agent_id:int=Field(...,gt=0)


class TicketResponse(BaseModel):
    id:int
    complaint_id:int
    agent_id:Optional[int]
    assigned_at:Optional[datetime]
    created_at:datetime

    model_config=ConfigDict(from_attributes=True)


# resolution schemas

class ResolutionCreate(BaseModel):
    resolution_note:str=Field(...,min_length=5)

    @field_validator("resolution_note")
    @classmethod
    def validate_resolution_note(cls,v):
        if not v or not v.strip():
            raise ValueError("resolution note cannot be empty")
        return v.strip()


class ResolutionResponse(BaseModel):
    id:int
    ticket_id:int
    resolution_note:str
    resolved_by:int
    resolved_at:datetime

    model_config=ConfigDict(from_attributes=True)


# history schemas

class TicketHistoryResponse(BaseModel):
    id:int
    ticket_id:int
    action:str
    performed_by:int
    remarks:Optional[str]
    created_at:datetime

    model_config=ConfigDict(from_attributes=True)


# create agent schema

class CreateAgent(BaseModel):
    name:str=Field(...,min_length=2,max_length=100)
    email:EmailStr
    password:str=Field(...,min_length=6,max_length=100)

    @field_validator("name")
    @classmethod
    def validate_name(cls,v):
        if not v or not v.strip():
            raise ValueError("name cannot be empty")
        return v.strip()


class AgentTicketResponse(BaseModel):
    id:int
    complaint_id:int
    agent_id:Optional[int]
    assigned_at:Optional[datetime]

    model_config=ConfigDict(from_attributes=True)


# pagination

class PaginationParams(BaseModel):
    page:int=Field(default=1,ge=1)
    limit:int=Field(default=10,ge=1,le=100)


# sla reports

class OverdueTicketResponse(BaseModel):
    ticket_id:int
    complaint_title:str
    priority:PriorityEnum
    assigned_at:datetime


class SLAComplianceResponse(BaseModel):
    total_tickets:int
    resolved_within_sla:int
    compliance_percentage:float