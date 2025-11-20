from sqlmodel import SQLModel, Field
from datetime import datetime
from typing import Optional

class Registre(SQLModel, table=True):
	id: Optional[int] = Field(default=None, primary_key=True)
	present: bool
	device_id: str
	data: datetime
	id_alumne: int
	id_professor: int
	id_modul: int