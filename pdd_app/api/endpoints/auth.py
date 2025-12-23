from jose import jwt
from passlib.context import CryptContext
from fastapi.security import (OAuth2PasswordBearer,
                              OAuth2PasswordRequestForm)
from datetime import timedelta, datetime
from pdd_app.db.database import SessionLocale
from typing import Optional
from pdd_app.db.schema import UserProfileSchema, UserProfileLoginSchema
from pdd_app.db.models import UserProfile, RefreshToken
from fastapi import Depends, HTTPException, APIRouter
from sqlalchemy.orm import Session
from pdd_app.db.config import (SECRET_KEY,  ALGORITHM,
                               ACCESS_TOKEN_EXPIRE_MINUTES,
                               REFRESH_TOKEN_EXPIRE_DAYS)





auth_router = APIRouter(prefix='/auth', tags=['Auth'])
oauth2_schema = OAuth2PasswordBearer(tokenUrl='/auth/login/')
password_context = CryptContext(schemes=['bcrypt'], deprecated='auto')

async def get_db():
    db = SessionLocale()
    try:
        yield db
    finally:
        db.close()


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta if expires_delta else timedelta(minutes=10))
    to_encode.update({'exp': expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def create_refresh_token(data: dict):
    return create_access_token(data, expires_delta=timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS))


def verify_password(plain_password, hash_password):
    return password_context.verify(plain_password, hash_password)


def get_password_hash(password):
    return password_context.hash(password)


@auth_router.post('/register/')
async def register(user: UserProfileSchema, db: Session = Depends(get_db)):
    user_db = db.query(UserProfile).filter(UserProfile.username == user.username).first()
    if user_db:
        raise HTTPException(status_code=400, detail='username is already taken')
    new_hash_pass = get_password_hash(user.password)
    new_user = UserProfile(
        username=user.username,
        email=user.email,
        password=new_hash_pass,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {'message': 'Saved'}


@auth_router.post('/login/')
async def login(
    form_data: UserProfileLoginSchema,
    db: Session = Depends(get_db)
):
    user = db.query(UserProfile).filter(
        UserProfile.email == form_data.email
    ).first()

    if not user or not verify_password(form_data.password, user.password):
        raise HTTPException(status_code=401, detail='Wrong data')

    access_token = create_access_token({'sub': str(user.id)})
    refresh_token = create_refresh_token({'sub': str(user.id)})

    db.add(RefreshToken(token=refresh_token, user_id=user.id))
    db.commit()

    return {
        'access_token': access_token,
        'refresh_token': refresh_token,
        'token_type': 'bearer'
    }



@auth_router.post('/logout/')
async def logout(refresh_token: str, db: Session = Depends(get_db)):
    stored_token = db.query(RefreshToken).filter(RefreshToken.token == refresh_token).first()
    if not stored_token:
        raise HTTPException(status_code=404, detail='Refresh token not found')

    db.delete(stored_token)
    db.commit()
    return {'message': 'u are out'}


@auth_router.post('/refresh/')
async def refresh(refresh_token: str, db: Session = Depends(get_db)):
    token_entry = db.query(RefreshToken).filter(RefreshToken.token == refresh_token).first()
    if not token_entry:
        raise HTTPException(status_code=404, detail='Token not found')

    access_token = create_access_token({'sub': token_entry.user_id})

    return {'access_token': access_token, 'token_type': 'bearer'}