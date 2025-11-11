from sqlmodel import SQLModel, Field

class User(SQLModel, table=True):
    user_id: int
    name: str
    cognoms: str
    curs: str
    email: str
    DNI: str
