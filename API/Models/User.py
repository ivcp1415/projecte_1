from sqlmodel import SQLModel, Field

class User(SQLModel, table=True):
    id: int = Field(default=None, primary_key=True)
    nuid: str
    name: str
    cognoms: str
    curs: str
    email: str
    DNI: str
    tipus: str

class UserRequest(SQLModel):
    nuid: str
    name: str
    cognoms: str
    curs: str
    email: str
    DNI: str
    tipus: str

class UserResponse(SQLModel):
    nuid: str
    name: str
    cognoms: str
    curs: str
    email: str
    DNI: str
    tipus: str
