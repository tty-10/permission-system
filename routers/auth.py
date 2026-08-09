"""认证路由：登录、注册、注销、Token刷新"""
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from database import get_db
from models import User
from schemas import (
    LoginForm, TokenOut, RefreshForm,
    UserCreate, UserOut, ApiResponse,
    ChangePassword,
)
from auth import (
    create_access_token, create_refresh_token,
    decode_token, verify_password, get_password_hash,
    get_current_user,
)
from crud.users import create_user, get_user_by_username, change_password
from crud.audit import log_action

router = APIRouter(prefix="/api/v1/auth", tags=["认证"])


@router.post("/token", include_in_schema=False)
def oauth2_token(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """OAuth2 标准 Token 端点（供 Swagger Authorize 使用）"""
    user = db.query(User).filter(User.username == form.username).first()
    if not user or not verify_password(form.password, user.password_hash):
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="用户已被禁用")

    access_token = create_access_token({"sub": user.username, "user_id": user.id})
    return {"access_token": access_token, "token_type": "bearer"}


@router.post("/login", response_model=ApiResponse)
def login(form: LoginForm, request: Request, db: Session = Depends(get_db)):
    """用户登录（JSON 格式）"""
    user = db.query(User).filter(User.username == form.username).first()
    if not user or not verify_password(form.password, user.password_hash):
        log_action(db, None, form.username, "login", detail="密码错误", status="failure")
        raise HTTPException(status_code=401, detail="用户名或密码错误")

    if not user.is_active:
        log_action(db, user.id, user.username, "login", detail="用户已禁用", status="failure")
        raise HTTPException(status_code=403, detail="用户已被禁用")

    # 创建 Token
    token_data = {"sub": user.username, "user_id": user.id}
    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)

    log_action(
        db, user.id, user.username, "login",
        detail=f"用户登录成功",
        ip_address=request.client.host if request.client else "",
    )

    return ApiResponse(data={
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
    })


@router.post("/register", response_model=ApiResponse)
def register(data: UserCreate, db: Session = Depends(get_db)):
    """用户注册"""
    if get_user_by_username(db, data.username):
        raise HTTPException(status_code=400, detail="用户名已存在")

    user = create_user(
        db,
        username=data.username,
        password=data.password,
        real_name=data.real_name,
        phone=data.phone,
        email=data.email,
    )

    return ApiResponse(
        message="注册成功",
        data=UserOut(
            id=user.id,
            username=user.username,
            real_name=user.real_name,
            phone=user.phone,
            email=user.email,
            avatar=user.avatar,
            gender=user.gender,
            is_active=user.is_active,
            is_superuser=user.is_superuser,
            role_names=user.role_names,
            permission_codes=user.permission_codes,
            created_at=user.created_at,
        ).model_dump()
    )


@router.post("/refresh", response_model=ApiResponse)
def refresh_token(form: RefreshForm, db: Session = Depends(get_db)):
    """刷新 Access Token"""
    try:
        payload = decode_token(form.refresh_token)
        if payload.get("type") != "refresh":
            raise HTTPException(status_code=400, detail="Token 类型错误")
        user = db.query(User).filter(User.username == payload.get("sub")).first()
        if not user or not user.is_active:
            raise HTTPException(status_code=401, detail="用户不存在或已禁用")
        access_token = create_access_token({"sub": user.username, "user_id": user.id})
        return ApiResponse(data={"access_token": access_token, "token_type": "bearer"})
    except Exception:
        raise HTTPException(status_code=401, detail="Refresh Token 无效")


@router.post("/logout", response_model=ApiResponse)
def logout(
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """注销"""
    log_action(
        db, current_user.id, current_user.username, "logout",
        ip_address=request.client.host if request.client else "",
    )
    return ApiResponse(message="注销成功")


@router.get("/me", response_model=ApiResponse)
def get_profile(current_user: User = Depends(get_current_user)):
    """获取当前用户信息"""
    return ApiResponse(data=UserOut(
        id=current_user.id,
        username=current_user.username,
        real_name=current_user.real_name,
        phone=current_user.phone,
        email=current_user.email,
        avatar=current_user.avatar,
        gender=current_user.gender,
        is_active=current_user.is_active,
        is_superuser=current_user.is_superuser,
        role_names=current_user.role_names,
        permission_codes=current_user.permission_codes,
        created_at=current_user.created_at,
    ).model_dump())


@router.put("/password", response_model=ApiResponse)
def update_password(
    data: ChangePassword,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """修改密码"""
    if not change_password(db, current_user.id, data.old_password, data.new_password):
        raise HTTPException(status_code=400, detail="原密码错误")
    return ApiResponse(message="密码修改成功")


@router.put("/profile", response_model=ApiResponse)
def update_profile(
    data: dict,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """更新个人信息"""
    allowed_fields = {"real_name", "phone", "email", "gender"}
    for key, value in data.items():
        if key in allowed_fields and hasattr(current_user, key):
            setattr(current_user, key, value)
    db.commit()
    db.refresh(current_user)
    return ApiResponse(message="更新成功")
