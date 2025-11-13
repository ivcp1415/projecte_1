from sqlmodel import SQLModel
from datetime import datetime

class RegistreRead(SQLModel):
    id: int
    present: bool
    data: datetime
    id_alumne: int
    id_professor: int
    id_modul: int