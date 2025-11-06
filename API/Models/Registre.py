from sqlmodel import SQLModel, Field
from datetime import datetime

class Registre(SQLModel, table=True):
	id: int = Field(primary_key=True)
	data: datetime
	present: bool
	id_alumne: int 
	id_professor: int
	id_modul: int
