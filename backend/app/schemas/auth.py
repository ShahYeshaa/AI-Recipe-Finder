from pydantic import (
    BaseModel,
    EmailStr,
    field_validator
)

import re


USERNAME_REGEX = r"^[A-Za-z0-9]{3,10}$"

PASSWORD_REGEX = r"^(?=.*\d).{8,15}$"


class RegisterRequest(BaseModel):
    email: EmailStr
    username: str
    password: str

    @field_validator("username")
    @classmethod
    def validate_username(cls, value):

        if not re.match(
            USERNAME_REGEX,
            value
        ):
            raise ValueError(
                "Username must be 3-10 characters and contain only letters and numbers"
            )

        return value

    @field_validator("password")
    @classmethod
    def validate_password(cls, value):

        if not re.match(
            PASSWORD_REGEX,
            value
        ):
            raise ValueError(
                "Password must be 8-15 characters and contain at least one number"
            )

        return value


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class RefreshRequest(BaseModel):
    refresh_token: str


class UpdateUsernameRequest(BaseModel):
    username: str

    @field_validator("username")
    @classmethod
    def validate_username(cls, value):

        if not re.match(
            USERNAME_REGEX,
            value
        ):
            raise ValueError(
                "Username must be 3-10 characters and contain only letters and numbers"
            )

        return value