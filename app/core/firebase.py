import firebase_admin
from firebase_admin import credentials, auth
from .config import settings

cred = credentials.Certificate(settings.FIREBASE_CREDENTIALS)

if not firebase_admin._apps:
    firebase_admin.initialize_app(cred)

def verify_firebase_token(token: str):
    try:
        return auth.verify_id_token(token)
    except Exception:
        return None