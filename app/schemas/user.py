from datetime import datetime

from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    ConfigDict,
    field_validator,
    model_validator
)


class UserCreate(BaseModel):
    first_name: str = Field(min_length=1, max_length=50)
    last_name: str = Field(min_length=1, max_length=50)
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(min_length=12)

    @field_validator("password")
    @classmethod
    def validate_password(cls, value):
        if len(value.encode("utf-8")) > 72:
            raise ValueError("Password exceeds 72 bytes")
        return value


class UserLogin(BaseModel):
    username: str
    password: str


class UserResponse(BaseModel):
    id: int
    first_name: str
    last_name: str
    username: str
    email: EmailStr
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class UserProfileUpdate(BaseModel):
    first_name: str | None = Field(
        default=None, min_length=1, max_length=50
    )
    last_name: str | None = Field(
        default=None, min_length=1, max_length=50
    )
    username: str | None = Field(
        default=None, min_length=3, max_length=50
    )
    email: EmailStr | None = None

    @model_validator(mode="after")
    def reject_null_values(self):
        for field in self.model_fields_set:
            if getattr(self, field) is None:
                raise ValueError(f"{field} cannot be null")
        return self


class PasswordChange(BaseModel):
    current_password: str
    new_password: str = Field(min_length=12)
    confirm_password: str

    @field_validator("new_password")
    @classmethod
    def validate_password(cls, value):
        if len(value.encode("utf-8")) > 72:
            raise ValueError("Password exceeds 72 bytes")
        return value

    @model_validator(mode="after")
    def validate_password_change(self):
        if self.new_password != self.confirm_password:
            raise ValueError("New passwords do not match")

        if self.current_password == self.new_password:
            raise ValueError(
                "New password must differ from current password"
            )

        return self


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"