from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models.user import User

from app.schemas.user import (
    UserCreate,
    UserProfileUpdate,
    PasswordChange
)

from app.core.security import (
    hash_password,
    verify_password
)


def get_user_by_id(db: Session, user_id: int):

    return db.get(User, user_id)


def get_user_by_username(db: Session, username: str):

    return db.scalar(
        select(User).where(User.username == username)
    )


def get_user_by_email(db: Session, email: str):

    return db.scalar(
        select(User).where(User.email == email)
    )


def create_user(db: Session, user_data: UserCreate):

    if get_user_by_username(db, user_data.username):
        raise ValueError("Username already exists")

    if get_user_by_email(db, user_data.email):
        raise ValueError("Email already exists")

    user = User(
        first_name=user_data.first_name,
        last_name=user_data.last_name,
        username=user_data.username,
        email=user_data.email,
        password_hash=hash_password(user_data.password)
    )

    try:

        db.add(user)
        db.commit()
        db.refresh(user)

    except IntegrityError as exc:

        db.rollback()

        raise ValueError(
            "Username or email already exists"
        ) from exc

    return user


def authenticate_user(
    db: Session,
    username: str,
    password: str
):

    user = get_user_by_username(db, username)

    if not user:
        return None

    if not verify_password(password, user.password_hash):
        return None

    if not user.is_active:
        return None

    return user


def update_user_profile(
    db: Session,
    user: User,
    profile_data: UserProfileUpdate
):

    updates = profile_data.model_dump(
        exclude_unset=True
    )

    if "username" in updates:

        existing_user = get_user_by_username(
            db,
            updates["username"]
        )

        if existing_user and existing_user.id != user.id:
            raise ValueError("Username already exists")

    if "email" in updates:

        existing_user = get_user_by_email(
            db,
            updates["email"]
        )

        if existing_user and existing_user.id != user.id:
            raise ValueError("Email already exists")

    for field, value in updates.items():
        setattr(user, field, value)

    try:

        db.commit()
        db.refresh(user)

    except IntegrityError as exc:

        db.rollback()

        raise ValueError(
            "Username or email already exists"
        ) from exc

    return user


def change_user_password(
    db: Session,
    user: User,
    password_data: PasswordChange
):

    if not verify_password(
        password_data.current_password,
        user.password_hash
    ):
        raise ValueError(
            "Current password is incorrect"
        )

    user.password_hash = hash_password(
        password_data.new_password
    )

    db.commit()
    db.refresh(user)