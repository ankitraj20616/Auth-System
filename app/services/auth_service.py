
from firebase_admin import auth
from firebase_admin._auth_utils import EmailAlreadyExistsError
import requests
from sqlalchemy.orm import Session
from fastapi import Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi import HTTPException, status
from ..models.user import User
from ..schemas.user import UserCreate
from ..db.db_config import get_db
from ..core.firebase import verify_firebase_token
from ..core.config import settings

def create_user_firebase(user_data: UserCreate):
    try:
        return auth.create_user(email= user_data.email, password= user_data.password)
    except EmailAlreadyExistsError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered. Please login instead."
        )

def get_or_create_user(firebase_user, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.firebase_uid == firebase_user.uid).first()
    if not user:
        user = User(
            firebase_uid= firebase_user.uid,
            email = firebase_user.email
        )
        db.add(user)
        db.commit()
        db.refresh(user)
    return user

security = HTTPBearer()

def get_current_user(
        creds: HTTPAuthorizationCredentials= Depends(security),
        db: Session = Depends(get_db)
):
    token = creds.credentials
    decoded = verify_firebase_token(token)
    user = db.query(User).filter(
        User.firebase_uid == decoded["uid"]
    ).first()
    if not user:
        raise HTTPException(status_code= status.HTTP_404_NOT_FOUND, detail= "User Not Found")
    return user




FIREBASE_LOGIN_URL = (
    "https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword"
)

def firebase_login(email: str, password: str):
    payload = {
        "email": email,
        "password": password,
        "returnSecureToken": True,
    }
    response = requests.post(
        FIREBASE_LOGIN_URL, 
        params={"key": settings.FIREBASE_API_KEY},
        json= payload
    )
    if response.status_code != 200:
        raise HTTPException(
            status_code= status.HTTP_401_UNAUTHORIZED,
            detail= "Invalid email or password"
        )
    return response.json()

FIREBASE_REFRESH_URL = "https://securetoken.googleapis.com/v1/token"

def refresh_firebase_token(refresh_token: str):
    payload = {
        "grant_type": "refresh_token",
        "refresh_token": refresh_token,
    }
    response = requests.post(
        FIREBASE_REFRESH_URL,
        params= {"key": settings.FIREBASE_API_KEY},
        data= payload,
        timeout= 10,
    )
    if response.status_code != 200:
        raise HTTPException(
            status_code= status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token",
        )
    data = response.json()
    return {
        "access_token": data["access_token"],
        "refresh_token": data["refresh_token"],
        "expires_in": int(data["expires_in"]),
    }