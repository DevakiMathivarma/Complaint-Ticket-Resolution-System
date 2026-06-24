# auth service functions

from fastapi import HTTPException,status
from sqlalchemy.orm import Session
from app.models import User,UserRole
from app.schema.schema import UserRegister,UserLogin,CreateAgent
from app.utils.auth import hash_password,verify_password,create_access_token


# register user service

def register_user_service(payload:UserRegister,db:Session):
    existing_user=db.query(User).filter(User.email==payload.email).first()
    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="email already registered")
    user=User(name=payload.name.strip(),
              email=payload.email.lower(),
              password=hash_password(payload.password),
              role=UserRole.CUSTOMER,created_at=None)
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"message":"user registered successfully","user":user}


# login user service

def login_user_service(payload:UserLogin,db:Session):
    user=db.query(User).filter(User.email==payload.email.lower()).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="invalid email or password")
    if not verify_password(payload.password,user.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="invalid email or password")
    access_token=create_access_token(data={"sub":user.email,"role":user.role.value})
    return {"access_token":access_token,"token_type":"bearer","role":user.role,"user_id":user.id}


# get all users service

def get_users_service(db:Session):
    return db.query(User).all()


# get all agents service

def get_agents_service(db:Session):
    return db.query(User).filter(User.role==UserRole.AGENT).all()


# get user by id service

def get_user_by_id_service(user_id:int,db:Session):
    user=db.query(User).filter(User.id==user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="user not found")
    return user


# create default admin service

def create_default_admin_service(db:Session):
    admin=db.query(User).filter(User.role==UserRole.ADMIN).first()
    if admin:
        return admin
    admin_user=User(name="Admin",email="admin@gmail.com",password=hash_password("Admin@123"),role=UserRole.ADMIN)
    db.add(admin_user)
    db.commit()
    db.refresh(admin_user)
    return admin_user


# create support agent service

# create agent service

def create_agent_service(payload:CreateAgent,db:Session):
    existing_user=db.query(User).filter(User.email==payload.email.lower()).first()
    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="email already exists")
    agent=User(name=payload.name.strip(),email=payload.email.lower(),password=hash_password(payload.password),role=UserRole.AGENT)
    db.add(agent)
    db.commit()
    db.refresh(agent)
    return agent


# delete user service

def delete_user_service(user_id:int,db:Session):
    user=db.query(User).filter(User.id==user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="user not found")
    db.delete(user)
    db.commit()
    return {"message":"user deleted successfully"}


# get customer users service

def get_customers_service(db:Session):
    return db.query(User).filter(User.role==UserRole.CUSTOMER).all()


# count users service

def count_users_service(db:Session):
    total_users=db.query(User).count()
    total_agents=db.query(User).filter(User.role==UserRole.AGENT).count()
    total_customers=db.query(User).filter(User.role==UserRole.CUSTOMER).count()
    total_admins=db.query(User).filter(User.role==UserRole.ADMIN).count()
    return {"total_users":total_users,"total_agents":total_agents,"total_customers":total_customers,"total_admins":total_admins}