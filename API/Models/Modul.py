from datetime import datetime
from typing import List
from sqlalchemy import JSON, Column

from sqlmodel import SQLModel, Field


class Modul(SQLModel, table = True):
	id: int = Field(default=None, primary_key=True)
	name: str
	id_Professor: int
	hores_classe: List[str] = Field(sa_column=Column(JSON))
	horesTotals: int