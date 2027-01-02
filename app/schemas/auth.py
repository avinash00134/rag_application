from pydantic import BaseModel, ConfigDict, EmailStr, Field
Password = Field(min_length=10, max_length=128)
Name = Field(min_length=1, max_length=100)

class Register(BaseModel):
    email: EmailStr
    password: str = Password
    full_name: str = Name
class Login(BaseModel):
    otp: str | None = Field(None, max_length=6)
    email: EmailStr
    password: str = Field(max_length=128)
class Token(BaseModel): refresh_token: str
class Tokens(Token):
    access_token: str
    token_type: str = "bearer"
class Profile(BaseModel): full_name: str = Name
class ChangePassword(BaseModel):
    current_password: str = Field(max_length=128)
    new_password: str = Password
class Forgot(BaseModel): email: EmailStr
class Reset(BaseModel):
    token: str
    new_password: str = Password
class Confirm(BaseModel): password: str = Field(max_length=128)
class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    email: str
    full_name: str
    role: str
