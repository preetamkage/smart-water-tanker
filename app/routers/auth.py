from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import hash_password, verify_password, verify_token
from app.db.database import SessionLocal
from app.models.models import SupplierProfile, TankerProfile, User
from app.schemas.profile import (
    SupplierProfileCreate,
    SupplierProfileResponse,
    SupplierProfileUpdate,
    TankerProfileCreate,
    TankerProfileResponse,
    TankerProfileUpdate,
)
from app.schemas.user import LoginRequest, TokenResponse, UserRegistrationRequest, UserResponse

security = HTTPBearer()

router = APIRouter(prefix="/auth", tags=["auth"])


def get_db():
    """Dependency to get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(get_db)) -> User:
    """
    Dependency to get the current authenticated user from JWT token.
    
    Args:
        credentials: HTTP Bearer token credentials
        db: Database session
        
    Returns:
        The authenticated User object
        
    Raises:
        HTTPException: 401 if token is missing, invalid, expired, or user is inactive
    """
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authorization header is missing.",
        )
    
    token = credentials.credentials
    
    # Verify JWT token
    try:
        payload = verify_token(token, settings.jwt_secret_key)
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token.",
        )
    
    # Extract user ID from token
    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token: missing user ID.",
        )
    
    # Load user from database
    try:
        user_id = int(user_id)
        user = db.query(User).filter(User.id == user_id).first()
    except (ValueError, TypeError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid user ID in token.",
        )
    
    # Check if user exists
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found.",
        )
    
    # Check if user account is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account is inactive.",
        )
    
    return user


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(request: UserRegistrationRequest, db: Session = Depends(get_db)):
    """
    Register a new user.
    
    Only CUSTOMER and SUPPLIER roles are allowed.
    ADMIN accounts must be created through admin operations.
    """
    # Check if email already exists
    existing_user = db.query(User).filter(User.email == request.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email address is already registered.",
        )
    
    # Hash the password
    password_hash = hash_password(request.password)
    
    # Create new user
    new_user = User(
        name=request.name,
        email=request.email,
        phone=request.phone,
        password_hash=password_hash,
        role=request.role,
        is_active=True,
    )
    
    # Save to database
    try:
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while creating the user.",
        )
    
    return new_user


@router.post("/login", response_model=TokenResponse, status_code=status.HTTP_200_OK)
def login(request: LoginRequest, db: Session = Depends(get_db)):
    """
    User login endpoint.
    
    Returns JWT access token upon successful authentication.
    """
    # Find user by email
    user = db.query(User).filter(User.email == request.email).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )
    
    # Verify password
    if not verify_password(request.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )
    
    # Check if account is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This account has been deactivated. Contact support.",
        )
    
    # Generate JWT token
    token_data = {
        "sub": str(user.id),  # Subject: user ID
        "email": user.email,
        "role": user.role,
    }
    
    # Calculate expiration time
    expires_delta = timedelta(minutes=settings.token_expiration_minutes)
    expire_time = datetime.utcnow() + expires_delta
    token_data["exp"] = expire_time
    
    # Encode JWT
    access_token = jwt.encode(
        token_data,
        settings.jwt_secret_key,
        algorithm="HS256",
    )
    
    return TokenResponse(access_token=access_token, token_type="bearer")


@router.get("/me", response_model=UserResponse, status_code=status.HTTP_200_OK)
def get_me(current_user: User = Depends(get_current_user)):
    """
    Get the current authenticated user's information.
    
    Requires a valid JWT Bearer token.
    Returns the authenticated user's safe information (no password_hash).
    """
    return current_user


@router.post("/supplier/profile", response_model=SupplierProfileResponse, status_code=status.HTTP_201_CREATED)
def create_supplier_profile(
    request: SupplierProfileCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if db.query(SupplierProfile).filter(SupplierProfile.user_id == current_user.id).first():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Supplier profile already exists.")

    profile = SupplierProfile(user_id=current_user.id, **request.model_dump())
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return profile


@router.get("/supplier/profile", response_model=SupplierProfileResponse)
def get_supplier_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = db.query(SupplierProfile).filter(SupplierProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Supplier profile not found.")
    return profile


@router.patch("/supplier/profile", response_model=SupplierProfileResponse)
def update_supplier_profile(
    request: SupplierProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = db.query(SupplierProfile).filter(SupplierProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Supplier profile not found.")

    for field, value in request.model_dump(exclude_unset=True).items():
        setattr(profile, field, value)
    db.commit()
    db.refresh(profile)
    return profile


def _get_supplier_profile_for_user(current_user: User, db: Session) -> SupplierProfile:
    profile = db.query(SupplierProfile).filter(SupplierProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Create a supplier profile before creating a tanker profile.",
        )
    return profile


@router.post("/tanker/profile", response_model=TankerProfileResponse, status_code=status.HTTP_201_CREATED)
def create_tanker_profile(
    request: TankerProfileCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    supplier = _get_supplier_profile_for_user(current_user, db)
    if db.query(TankerProfile).filter(TankerProfile.supplier_id == supplier.id).first():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Tanker profile already exists.")

    tanker = TankerProfile(supplier_id=supplier.id, **request.model_dump())
    db.add(tanker)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Vehicle number is already registered.")
    db.refresh(tanker)
    return tanker


@router.get("/tanker/profile", response_model=TankerProfileResponse)
def get_tanker_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    supplier = _get_supplier_profile_for_user(current_user, db)
    tanker = db.query(TankerProfile).filter(TankerProfile.supplier_id == supplier.id).first()
    if not tanker:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tanker profile not found.")
    return tanker


@router.patch("/tanker/profile", response_model=TankerProfileResponse)
def update_tanker_profile(
    request: TankerProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    supplier = _get_supplier_profile_for_user(current_user, db)
    tanker = db.query(TankerProfile).filter(TankerProfile.supplier_id == supplier.id).first()
    if not tanker:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Tanker profile not found.")

    for field, value in request.model_dump(exclude_unset=True).items():
        setattr(tanker, field, value)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Vehicle number is already registered.")
    db.refresh(tanker)
    return tanker
