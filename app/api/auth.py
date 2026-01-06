from fastapi import Depends, APIRouter, HTTPException, status
from sqlalchemy.orm import Session
from firebase_admin import auth as firebase_auth
from ..schemas.user import (UserResponse, UserSignup, UserCreate, TokenResponse, UserLogin, RefreshTokenRequest, RefreshTokenResponse)
from ..db.db_config import get_db
from ..services.auth_service import (create_user_firebase, get_or_create_user, get_current_user, firebase_login, refresh_firebase_token)



router = APIRouter(prefix= "/auth", tags=["Auth"])

@router.post("/signup", response_model= UserResponse)
def signup(data: UserSignup, db: Session = Depends(get_db)):
    try:
        if data.password != data.confirm_password:
            raise HTTPException(status_code= status.HTTP_400_BAD_REQUEST, detail= "Password and confirm password missmatched!")
        data = UserCreate(
            email= data.email,
            password= data.password
        )
        firebase_user = create_user_firebase(data)
        user = get_or_create_user(firebase_user, db)
        return UserResponse(
            id= user.id,
            email= user.email
        )
    except Exception as e:
        raise HTTPException(status_code= status.HTTP_400_BAD_REQUEST, detail=f"Error: {e}")

@router.post("/login", response_model= TokenResponse)
def login(data: UserLogin, db: Session= Depends(get_db)):
    try:
        firebase_data = firebase_login(data.email, data.password)
        id_token = firebase_data["idToken"]
        refresh_token = firebase_data["refreshToken"]
        expire_time = int(firebase_data["expiresIn"])
        decoded = firebase_auth.verify_id_token(id_token)
        firebase_user = firebase_auth.get_user(decoded["uid"])
        get_or_create_user(firebase_user,  db)
        return {
            "access_token": id_token,
            "refresh_token": refresh_token,
            "expires_in": expire_time,
            "token_type": "Bearer"
        }
    except Exception as e:
        raise HTTPException(status_code= status.HTTP_400_BAD_REQUEST, detail=f"Error: {e}")

@router.post("/refresh", response_model= RefreshTokenResponse)
def refresh_token(data: RefreshTokenRequest):
    try:
        token = refresh_firebase_token(data.refresh_token)
        return {
        "access_token": token["access_token"],
        "refresh_token": token["refresh_token"],
        "expires_in": token["expires_in"],
        "token_type": "Bearer",
    }
    except Exception as e:
        raise HTTPException(status_code= status.HTTP_400_BAD_REQUEST, detail=f"Error: {e}")


@router.get("/curr_user", response_model= UserResponse)
def curr_user(user= Depends(get_current_user)):
    return UserResponse(
        id= user.id,
        email= user.email
    )

@router.get("/protected")
def protected_route(user = Depends(get_current_user)):
    return {
        "message": "Access granted",
        "email": user.email
    }