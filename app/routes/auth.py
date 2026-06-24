# auth routes

from fastapi import APIRouter,Depends,status
from sqlalchemy.orm import Session

from app.db import get_db
from app.schema.schema import UserRegister,UserLogin,UserResponse,Token,CreateAgent
from app.services.auth_service import register_user_service,login_user_service,get_users_service,get_agents_service,get_user_by_id_service,get_customers_service,count_users_service,create_agent_service
from app.utils.auth import admin_required,get_current_user
from app.models import User

router=APIRouter(prefix="/auth",tags=["Authentication"])


# register user

@router.post("/register",response_model=dict,status_code=status.HTTP_201_CREATED)
def register_user(payload:UserRegister,db:Session=Depends(get_db)):
    return register_user_service(payload,db)


# login user

@router.post("/login",response_model=Token,status_code=status.HTTP_200_OK)
def login_user(payload:UserLogin,db:Session=Depends(get_db)):
    return login_user_service(payload,db)


# get current logged in user

@router.get("/me",response_model=UserResponse,status_code=status.HTTP_200_OK)
def get_profile(current_user:User=Depends(get_current_user)):
    return current_user


# get all users

@router.get("/users",response_model=list[UserResponse],status_code=status.HTTP_200_OK)
def get_users(db:Session=Depends(get_db),current_user:User=Depends(admin_required)):
    return get_users_service(db)


# get all agents

@router.get("/agents",response_model=list[UserResponse],status_code=status.HTTP_200_OK)
def get_agents(db:Session=Depends(get_db),current_user:User=Depends(admin_required)):
    return get_agents_service(db)


# get all customers

@router.get("/customers",response_model=list[UserResponse],status_code=status.HTTP_200_OK)
def get_customers(db:Session=Depends(get_db),current_user:User=Depends(admin_required)):
    return get_customers_service(db)


# get user by id

@router.get("/users/{user_id}",response_model=UserResponse,status_code=status.HTTP_200_OK)
def get_user(user_id:int,db:Session=Depends(get_db),current_user:User=Depends(admin_required)):
    return get_user_by_id_service(user_id,db)


# user statistics

@router.get("/statistics",response_model=dict,status_code=status.HTTP_200_OK)
def user_statistics(db:Session=Depends(get_db),current_user:User=Depends(admin_required)):
    return count_users_service(db)
# create support agent

@router.post("/agents",response_model=UserResponse,status_code=status.HTTP_201_CREATED)
def create_agent(payload:CreateAgent,db:Session=Depends(get_db),current_user:User=Depends(admin_required)):
    return create_agent_service(payload,db)