from sqlmodel import SQLModel, Field
from datetime import datetime

class Registre(SQLModel, table=True):
	id: int = Field(primary_key=True)
	data: datetime
	id_usuari: int
	id_modul: int

class RegistreRequest(SQLModel):
	data: datetime
	id_usuari: int
	id_modul: int

class RegistreResponse(SQLModel):
	data: datetime
	id_usuari: int
	id_modul: int
