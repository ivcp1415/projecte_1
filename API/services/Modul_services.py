from sqlmodel import select, any_

from ..Models.Modul import Modul


def get_moduls(db):
    stmt = select(Modul)
    result = db.exec(stmt).all()
    return result

def get_modul_by_id(id, db):
    stmt = select(Modul).where(Modul.id==id)
    result = db.exec(stmt).first()
    return Modul.model_validate(result) if result else None

def get_modul_by_hora(data, db):
    stmt = select(Modul).where(
        any_(Modul.hores_classe) == data
    )
    result = db.exec(stmt).one()
    return result

def post_modul(modul, db):
    db.add(modul)
    db.commit()
    return {"ok msg": "Modul creat correctament"}

def put_modul(id, name, horesTotals, db):
    stmt = select(Modul).where(Modul.id==id)
    modul = db.exec(stmt).one()
    modul.name = name
    modul.horesTotals = horesTotals
    db.add(modul)
    db.commit()
    return {"ok msg": "Modul actualitzat correctament"}

def patch_modul_name(id, name, db):
    stmt = select(Modul).where(Modul.id==id)
    modul = db.exec(stmt).one()
    modul.name = name
    db.add(modul)
    db.commit()
    return {"ok msg": "Nom del Modul canviat correctament"}

def patch_modul_hores(id, horesTotals, db):
    stmt = select(Modul).where(Modul.id==id)
    modul = db.exec(stmt).one()
    modul.horesTotals = horesTotals
    db.add(modul)
    db.commit()
    return {"ok msg": "Hores del Modul canviades correctament"}

def delete_modul(id, db):
    stmt = select(Modul).where(Modul.id==id)
    modul = db.exec(stmt).one()
    db.delete(modul)
    db.commit()
    return {"ok msg": "Modul eliminat correctament"}