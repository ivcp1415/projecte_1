from sqlmodel import SQLModel
from datetime import datetime

class RegistreRequest(SQLModel):
	data: datetime
	present: bool
	id_alumne: int
	id_professor: int
	id_modul: int