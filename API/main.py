from typing import List

from fastapi import FastAPI
from fastapi.params import Depends
from sqlmodel import SQLModel, create_engine, Session, select
from dotenv import load_dotenv
import os

from starlette.middleware.cors import CORSMiddleware

from Models.Modul import Modul

app = FastAPI()

"""
    Addition of CORS for being able to load server resources from browser
"""
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# load environment variable
load_dotenv()

# configure db connection by retrieving .env data to create a connection object
DATABASE_URL = os.getenv("DATABASE_URL")
engine = create_engine(DATABASE_URL)

# create tables into db by migrating the objects
SQLModel.metadata.create_all(engine)

"""
    This function creates returns db object to work with session-
    when finished, db session is closed. 
"""
def get_db():
    db = Session(engine)
    try:
        yield db
    finally:
        db.close()


"""
 AQUI VA EL CRUD DEL USER
"""


"""
    CRUD MODUL
"""

@app.get("/moduls", response_model=List[Modul])
def get_moduls(db: Session = Depends(get_db)):
    stmt = select(Modul)
    result = db.exec(stmt).all()
    return result

@app.get("/modul/{id}", response_model=Modul)
def get_modul_by_id(id: int, db: Session = Depends(get_db)):
    stmt = select(Modul).where(Modul.id==id)
    result = db.exec(stmt).all()
    return result


@app.post("/modul", response_model=dict)
def post_modul(modul: Modul, db: Session = Depends(get_db)):
    db.add(modul)
    db.commit()
    return {"ok msg": "Modul creat correctament"}

@app.put("/modul/{id}", response_model=dict)
def put_modul(id: int, name: str, horesTotals: int, db: Session = Depends(get_db)):
    stmt = select(Modul).where(Modul.id==id)
    modul = db.exec(stmt).one()
    modul.name = name
    modul.horesTotals = horesTotals
    db.add(modul)
    db.commit()
    return {"ok msg": "Modul actualitzat correctament"}

@app.patch("/modul/name/{id}", response_model=dict)
def patch_modul_name(id: int, name: str, db: Session = Depends(get_db)):
    stmt = select(Modul).where(Modul.id==id)
    modul = db.exec(stmt).one()
    modul.name = name
    db.add(modul)
    db.commit()
    return {"ok msg": "Nom del Modul canviat correctament"}

@app.patch("/modul/hores/{id}", response_model=dict)
def patch_modul_hores(id: int, horesTotals: int, db: Session = Depends(get_db)):
    stmt = select(Modul).where(Modul.id==id)
    modul = db.exec(stmt).one()
    modul.horesTotals = horesTotals
    db.add(modul)
    db.commit()
    return {"ok msg": "Hores del Modul canviades correctament"}

@app.delete("/modul/{id}", response_model=dict)
def delete_modul(id: int, db: Session = Depends(get_db)):
    stmt = select(Modul).where(Modul.id==id)
    modul = db.exec(stmt).one()
    db.delete(modul)
    db.commit()
    return {"ok msg": "Modul eliminat correctament"}

"""
    CRUD REGISTRE
"""
