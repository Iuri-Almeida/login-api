from pydantic import BaseModel, EmailStr, SecretStr


class UserSchema(BaseModel):
    email: EmailStr
    password: SecretStr

    class Config:
        from_attributes = True
