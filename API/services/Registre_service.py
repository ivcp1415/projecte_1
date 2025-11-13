from sqlmodel import Session, select
from models.Registre import Registre
from fastapi import HTTPException

def get_registres_by_id_alumne(id: int, db: Session):
	statement = select(Registre).where(Registre.id_alumne == id)
	result = db.exec(statement).all()
	
	if result is None:
		raise HTTPException(status_code=404, detail="No hi ha cap registre")

	return result

def get_registres_by_id_professor(id: int, db: Session):
	statement = select(Registre).where(Registre.id_professor == id)
	result = db.exec(statement).all()
	
	if result is None:
		raise HTTPException(status_code=404, detail="No hi ha cap registre")

	return result

def get_registres_by_id_modul(id: int, db: Session):
	statement = select(Registre).where(Registre.id_modul == id)
	result = db.exec(statement).all()

	
	if result is None:
		raise HTTPException(status_code=404, detail="No hi ha cap registre")

	return result

def get_registres_all(db: Session):
	statement = select(Registre).order_by(Registre.id)
	result = db.exec(statement).all()

	if result is None:
		raise HTTPException(status_code=404, detail="No hi ha cap registre")

	return result

def modify_present(id: int, present: bool, db: Session):
	statement = select(Registre).where(Registre.id == id)

	registre = db.exec(statement).first()

	if registre is None:
		raise HTTPException(status_code=404, detail="Registre no trobat")

	registre.present = present

	db.add(registre)
	db.commit()

	return {"message": f"El registre {id} ara esta {'present' if present else 'absent'}"}