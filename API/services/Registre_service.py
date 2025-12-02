from sqlmodel import Session, select
from ..Models.Registre import Registre

def get_registres_by_id_alumne(id: int, db: Session):
	statement = select(Registre).where(Registre.id_alumne == id)
	result = db.exec(statement).all()
	return result

def get_registres_by_id_professor(id: int, db: Session):
	statement = select(Registre).where(Registre.id_professor == id)
	result = db.exec(statement).all()
	return result

def get_registres_by_id_modul(id: int, db: Session):
	statement = select(Registre).where(Registre.id_modul == id)
	result = db.exec(statement).all()
	return result

def get_registres_all(db: Session):
	statement = select(Registre)
	result = db.exec(statement).all()
	return result