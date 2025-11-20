from contextlib import asynccontextmanager

from sqlmodel import SQLModel, create_engine, Session, select, delete, update
from typing import List

from fastapi import FastAPI
from fastapi.params import Depends
from sqlmodel import SQLModel, create_engine, Session
from dotenv import load_dotenv
from fastapi import FastAPI, Depends

from projecte_1.API.Models.User import UserRequest, User, UserResponse
from projecte_1.API.services.user_service import post_user, get_user_by_id, get_alumnes
from services import Registre_service, register_service
import os

from starlette.middleware.cors import CORSMiddleware
# from models.Product import Product, ProductRequest, ProductResponse, ProductResponsePartial

from client import pubsub


# 👇 AFEGIR LIFESPAN PER GESTIONAR LA CONNEXIÓ IOT
@asynccontextmanager
async def lifespan(app: FastAPI):
    global registre_service, iot_client

    # Startup - Inicialitzar i connectar
    registre_service = register_service.RegistreService(engine)
    iot_client = pubsub.create_iot_client(registre_service)

    print("🔄 Connectant a AWS IoT...")
    iot_client.connect()  # 👈 AQUESTA ÉS LA LÍNIA MÉS IMPORTANT!
    print("✅ Connectat a AWS IoT Core")

    yield

    # Shutdown - Desconnectar
    print("🔌 Desconnectant de AWS IoT...")
    iot_client.disconnect()
    print("✅ Desconnectat de AWS IoT Core")

from services import Modul_services
from Models.Modul import Modul

# 👇 PASSAR EL LIFESPAN A FASTAPI
app = FastAPI(lifespan=lifespan)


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

## post user
@app.post("/api/user", response_model=dict)
def create_user_endpoint(user: UserRequest, db: Session = Depends(get_db)):
    try:
        post_user(user, db)
        return {"msg": "usuari creat correctament"}
    except Exception:
        return {"msg": "No s'ha pogut crear usuari"}

## get user by id
@app.get("/api/user/id}", response_model=UserResponse)
def get_user_by_id_endpoint(id: int, db: Session = Depends(get_db)):
    user = get_user_by_id(id, db)
    return user

## get alumnes
@app.get("/api/user/alumnes", response_model=list[UserResponse]):
def get_alumnes_endpoint(db: Session = Depends(get_db)):
    alumnes = get_alumnes(db)
    return alumnes

## get professors
@app.get("/api/user/professors", response_model=list[UserResponse])
def get_professors(db: Session = Depends(get_db)):
    # stmt
    stmt = select(User).where(User.tipus == "professor")
    ## load
    result = db.exec(stmt).all()

    ## validate
    professors = []
    for professor in result:
        try:
            professor_val = UserResponse.model_validate(professor)
            professors.append(professor_val)
        except ValueError:
            continue

    # return result
    return professors

## update user
@app.put("/api/user/{id}", response_model=dict)
def update_user_by_id(id: int, user: UserRequest, db: Session = Depends(get_db)):
    ## stmt
    stmt = update(User).where(User.id == id).values(nuid = user.nuid,
                                                    name = user.name,
                                                    cognoms = user.cognoms,
                                                    curs = user.curs,
                                                    email = user.email,
                                                    DNI = user.DNI,
                                                    tipus = user.tipus
    )

    ##
    result = db.exec(stmt)
    db.commit()

    return {"msg": "update successful"}

## get by name
@app.get("/api/user/{name}", response_model=list[UserResponse])
def get_user_by_name(name: str, db: Session = Depends(get_db)):
    ## stmt
    stmt = select(User).where(User.name == name)

    ## load
    result = db.exec(stmt).all()

    return result

## delete
@app.delete("/api/user/{id}")
def delete_user(id: int, db: Session = Depends(get_db)):



"""
    CRUD MODUL
"""

@app.get("/moduls", response_model=List[Modul])
def get_moduls(db: Session = Depends(get_db)):
    result = Modul_services.get_moduls(db)
    return result

@app.get("/modul/{id}", response_model=Modul)
def get_modul_by_id(id: int, db: Session = Depends(get_db)):
    result = Modul_services.get_modul_by_id(id, db)
    return result

@app.post("/modul", response_model=dict)
def post_modul(modul: Modul, db: Session = Depends(get_db)):
    result = Modul_services.post_modul(modul, db)
    return result

@app.put("/modul/{id}", response_model=dict)
def put_modul(id: int, name: str, horesTotals: int, db: Session = Depends(get_db)):
    result = Modul_services.put_modul(id, name, horesTotals, db)
    return result

@app.patch("/modul/name/{id}", response_model=dict)
def patch_modul_name(id: int, name: str, db: Session = Depends(get_db)):
    result = Modul_services.patch_modul_name(id, name, db)
    return result

@app.patch("/modul/hores/{id}", response_model=dict)
def patch_modul_hores(id: int, horesTotals: int, db: Session = Depends(get_db)):
    result = Modul_services.patch_modul_hores(id, horesTotals, db)
    return result

@app.delete("/modul/{id}", response_model=dict)
def delete_modul(id: int, db: Session = Depends(get_db)):
    result = Modul_services.delete_modul(id, db)
    return result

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