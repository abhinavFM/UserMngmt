from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder
from typing import List, Optional
from models import User, UserCreate, UserResponse

def create_user_service(user: UserCreate, db: Session):
    try:
        db_user = db.query(User).filter(User.email == user.email).first()
        if db_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already registered"
            )
        
        new_user = User(username=user.username, email=user.email)
        
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        return JSONResponse(
            status_code=status.HTTP_201_CREATED,
            content={"detail": "User created successfully", "data": jsonable_encoder(new_user)}
        )
        
    except Exception as e:
        db.rollback()
        if isinstance(e, HTTPException):
            raise e
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error creating user"
        )

def get_users_service(db: Session):
    try:
        users = db.query(User).all()
        if not users:
            return JSONResponse(
                status_code=status.HTTP_200_OK,
                content={"detail": "No users found", "data": []}
            )
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"detail": "Users retrieved successfully", "data": jsonable_encoder(users)}
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error retrieving users"
        )

def get_user_by_id_service(user_id: int, db: Session):
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if user is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"detail": "User retrieved successfully", "data": jsonable_encoder(user)}
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error retrieving user"
        )
