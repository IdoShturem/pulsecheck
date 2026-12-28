import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jwt.exceptions import InvalidTokenError
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import JWT_ALGORITHM, JWT_SECRET_KEY
from app.db import get_session
from app.models import User
from app.security import hash_password, verify_password

DUMMY_PASSWORD_HASH = hash_password("dummy-password-for-timing")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


def authenticate_user(session: Session, email: str, password: str) -> User | None:
    """Return the user if the email and password are correct, otherwise None."""
    user = None
    # Postgres text can't contain NUL, so no user can have such an email.
    if "\x00" not in email:
        user = session.scalar(select(User).where(User.email == email.lower()))
    if user is None:
        # Verify anyway, so the response time doesn't reveal which emails exist.
        verify_password(password, DUMMY_PASSWORD_HASH)
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user


def get_current_user(
    token: str = Depends(oauth2_scheme),
    session: Session = Depends(get_session),
) -> User:
    """Return the user the token belongs to, or respond with 401."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(
            token,
            JWT_SECRET_KEY,
            # Never trust the algorithm named in the token itself.
            algorithms=[JWT_ALGORITHM],
            # "exp" is checked only if present, so require it.
            options={"require": ["exp", "sub"]},
        )
    except InvalidTokenError:
        raise credentials_exception
    user = session.get(User, int(payload["sub"]))
    # The user may have been deleted since the token was issued.
    if user is None:
        raise credentials_exception
    return user
