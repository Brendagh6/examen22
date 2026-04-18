from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.cognito import CognitoConfig, CognitoTokenError, decode_and_verify_cognito_jwt
from app.core.config import settings
from app.core.security import token_subject
from app.core.security import hash_password
from app.db.deps import get_db
from app.models.user import User

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    creds: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    if not creds or creds.scheme.lower() != "bearer":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")

    if settings.auth_provider == "cognito":
        if not settings.cognito_issuer or not settings.cognito_app_client_id:
            raise HTTPException(status_code=500, detail="Cognito not configured")
        cfg = CognitoConfig(issuer=settings.cognito_issuer, app_client_id=settings.cognito_app_client_id)
        try:
            payload = decode_and_verify_cognito_jwt(creds.credentials, cfg)
        except CognitoTokenError:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

        email = payload.get("email") or payload.get("username") or payload.get("cognito:username")
        if not email:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

        user = db.query(User).filter(User.email == email).first()
        if not user:
            # Auto-provision para pruebas: crea el usuario local en base al email de Cognito
            user = User(email=str(email), hashed_password=hash_password("cognito"))
            db.add(user)
            db.commit()
            db.refresh(user)
        return user

    # Default: JWT local (fase 1)
    sub = token_subject(creds.credentials)
    if not sub:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    user = db.query(User).filter(User.email == sub).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return user

