from sqlmodel import SQLModel, create_engine, Session, select, delete, update
from dotenv import load_dotenv
from fastapi import FastAPI, Depends
from services import Registre_service
import os

from starlette.middleware.cors import CORSMiddleware

# from models.Product import Product, ProductRequest, ProductResponse, ProductResponsePartial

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
load_dotenv(dotenv_path=".env")
# configure db connection by retrieving .env data to create a connection object
URL = os.getenv("DATABASE_URL")
engine = create_engine(URL)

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


"""
    CRUD REGISTRE
"""

@app.get("/api/registre/alumne/{id}", response_model=list[dict])
async def read_registre_by_id(id: int, db: Session = Depends(get_db)):
    result = Registre_service.get_registres_by_id_alumne(id, db)
    return result

@app.get("/api/registre/professor/{id}", response_model=list[dict])
async def read_registre_by_professor_id(id: int, db: Session = Depends(get_db)):
    result = Registre_service.get_registres_by_id_professor(id, db)
    return result

@app.get("/api/registre/modul/{id}", response_model=list[dict])
async def read_registre_by_modul_id(id: int, db: Session = Depends(get_db)):
    result = Registre_service.get_registres_by_id_modul(id, db)
    return result

@app.get("/api/registre", response_model=list[dict])
async def read_all_registre(db: Session = Depends(get_db)):
    result = Registre_service.get_registres_all(db)
    return result

# @app.patch("/api/registre/{id}", response_model=str)
# async def 