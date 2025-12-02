from datetime import datetime

from sqlmodel import Session, select

from . import Modul_services
from ..Models.Registre import Registre
from ..Models import NFCData

def get_registres_by_id_usuari(id: int, db: Session):
	statement = select(Registre).where(Registre.id_usuari == id)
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

def create_registre_from_NFC(tag: NFCData, db: Session):
    ## retrieve nuid
    nuid = tag.tag_id

    ## call to get_id_modul

    # how can I introduce it??

def get_modul_actual(data: datetime, db: Session):
	modul = Modul_services.get_modul_by_hora(data, db)
	return modul.id