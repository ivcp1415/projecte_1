from contextlib import asynccontextmanager

from sqlmodel import SQLModel, create_engine, Session, select, delete, update
from dotenv import load_dotenv
from fastapi import FastAPI, Depends
from services import Registre_service, register_service
from typing import List
from responseModel.RegistreRead import RegistreRead
import os

from starlette.middleware.cors import CORSMiddleware
from fastapi import FastAPI
# from models.Product import Product, ProductRequest, ProductResponse, ProductResponsePartial

# from client import pubsub


# 👇 AFEGIR LIFESPAN PER GESTIONAR LA CONNEXIÓ IOT
# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     global registre_service, iot_client

#     # Startup - Inicialitzar i connectar
#     registre_service = register_service.RegistreService(engine)
#     iot_client = pubsub.create_iot_client(registre_service)

#     print("🔄 Connectant a AWS IoT...")
#     iot_client.connect()  # 👈 AQUESTA ÉS LA LÍNIA MÉS IMPORTANT!
#     print("✅ Connectat a AWS IoT Core")

#     yield

#     # Shutdown - Desconnectar
#     print("🔌 Desconnectant de AWS IoT...")
#     iot_client.disconnect()
#     print("✅ Desconnectat de AWS IoT Core")


# 👇 PASSAR EL LIFESPAN A FASTAPI
# app = FastAPI(lifespan=lifespan)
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

# Devuelve todos los registros de un alumno en especifico
@app.get("/api/registre/alumne/{id}", response_model=List[RegistreRead])
async def read_registre_by_id(id: int, db: Session = Depends(get_db)):
    result = Registre_service.get_registres_by_id_alumne(id, db)
    return result

# Devuelve todos los registros creados por un profesor en especifico
@app.get("/api/registre/professor/{id}", response_model=list[RegistreRead])
async def read_registre_by_professor_id(id: int, db: Session = Depends(get_db)):
    result = Registre_service.get_registres_by_id_professor(id, db)
    return result

# Devuelve todos los registros de un modulo
@app.get("/api/registre/modul/{id}", response_model=list[RegistreRead])
async def read_registre_by_modul_id(id: int, db: Session = Depends(get_db)):
    result = Registre_service.get_registres_by_id_modul(id, db)
    return result

# Devuelve todos los registros
@app.get("/api/registre", response_model=list[RegistreRead])
async def read_all_registre(db: Session = Depends(get_db)):
    result = Registre_service.get_registres_all(db)
    return result

# Modifica la asistencia en un registro
@app.patch("/api/registre/{id}", response_model=dict)
async def modify_present(id: int, present: bool, db: Session = Depends(get_db)):
    result = Registre_service.modify_present(id, present, db)
    return result