from typing import List

from sqlmodel import SQLModel, Field


class Modul(SQLModel, table = True):
	id: int = Field(default=None, primary_key=True)
	name: str
	id_Professor: int
	hores_classe: list
	horesTotals: int