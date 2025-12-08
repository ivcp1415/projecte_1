from datetime import datetime

from sqlmodel import Session, select

from . import Modul_services
from .Modul_services import get_modul_by_id
from ..Models.Registre import Registre
from ..Models import NFCData
from ..Models.User import UserResponse
from ..services.user_service import get_user_by_nuid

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
    # call get user by tag id
    user = get_user_by_nuid(nuid, db)
    if not user:
        return {"msg": "Could not create register"}

    ## call to get_id_modul
    #modul = get_modul_by_id(1, db)

    # how can I introduce it??
    register_entry = Registre(
        data = datetime.now(),
        id_usuari = 1,
        id_modul = 1
    )

    # add
    db.add(register_entry)
    db.commit()
    db.refresh(register_entry)
    return Registre.model_validate(register_entry)

def get_modul_actual(db: Session):
	modul = Modul_services.get_modul_by_id(1, db)
	return modul.id