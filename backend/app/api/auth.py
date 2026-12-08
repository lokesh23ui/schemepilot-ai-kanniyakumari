from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.core.security import create_access_token, get_current_user, hash_password, verify_password
from app.db.session import get_db
from app.models.entities import Role, User
from app.schemas.schemas import (
    DemoLoginRequest,
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    UserOut,
)
from app.services.audit_service import record_audit_log

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == payload.email.lower()).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account is deactivated")

    token = create_access_token(user.id, {"role": user.role.name})
    record_audit_log(
        db,
        user_id=user.id,
        user_email=user.email,
        action="USER_LOGIN",
        resource_type="auth",
        ip_address=request.client.host if request.client else "127.0.0.1",
    )
    db.commit()
    return TokenResponse(access_token=token, user=UserOut.model_validate(user))


@router.post("/demo-login", response_model=TokenResponse)
def demo_login(payload: DemoLoginRequest, request: Request, db: Session = Depends(get_db)):
    role_map = {
        "officer": "officer@schemepilot.gov.in",
        "admin": "admin@schemepilot.gov.in",
        "evaluator": "evaluator@schemepilot.gov.in",
    }
    target_email = role_map.get(payload.role.lower(), "officer@schemepilot.gov.in")
    user = db.query(User).filter(User.email == target_email).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Demo account not seeded")

    token = create_access_token(user.id, {"role": user.role.name, "demo": True})
    record_audit_log(
        db,
        user_id=user.id,
        user_email=user.email,
        action="DEMO_LOGIN",
        resource_type="auth",
        details={"role": user.role.name},
        ip_address=request.client.host if request.client else "127.0.0.1",
    )
    db.commit()
    return TokenResponse(access_token=token, user=UserOut.model_validate(user))


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(payload: RegisterRequest, request: Request, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == payload.email.lower()).first():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email is already registered")
    officer_role = db.query(Role).filter(Role.name == "officer").first()
    if not officer_role:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Default role missing")

    user = User(
        email=payload.email.lower(),
        full_name=payload.full_name,
        hashed_password=hash_password(payload.password),
        designation=payload.designation,
        department=payload.department,
        district=payload.district,
        role_id=officer_role.id,
        is_active=True,
        is_demo=False,
    )
    db.add(user)
    db.flush()
    record_audit_log(
        db,
        user_id=user.id,
        user_email=user.email,
        action="USER_REGISTER",
        resource_type="user",
        resource_id=user.id,
        ip_address=request.client.host if request.client else "127.0.0.1",
    )
    db.commit()
    db.refresh(user)
    token = create_access_token(user.id, {"role": user.role.name})
    return TokenResponse(access_token=token, user=UserOut.model_validate(user))


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    return UserOut.model_validate(current_user)
