from contextlib import asynccontextmanager
from sqlmodel import SQLModel, Session, select, update
from fastapi import FastAPI, Depends
from API.Models.User import UserRequest, User, UserResponse
from API.services.user_service import create_user, get_user_by_id, get_users
from API.services import Registre_service, pubsub_service, Modul_services
from starlette.middleware.cors import CORSMiddleware
from API.Models.Modul import Modul


# 👇 FIXED IMPORT - use absolute import
from projecte_1.client_iot.pubsub import create_iot_client
from db import engine, get_db

# Global variables
registre_service = None
iot_client = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global registre_service, iot_client

    # Startup - Initialize database first
    print("🔄 Creating database tables...")
    SQLModel.metadata.create_all(engine)

    # Then initialize services
    print("🔄 Initializing services...")
    registre_service = pubsub_service.RegistreService(engine)

    # Finally connect IoT client_iot
    print("🔄 Connecting to AWS IoT...")
    iot_client = create_iot_client(registre_service)

    try:
        iot_client.connect()
        print("✅ Connected to AWS IoT Core")
    except Exception as e:
        print(f"❌ Failed to connect to AWS IoT: {e}")
        iot_client = None

    yield

    # Shutdown
    if iot_client:
        print("🔌 Disconnecting from AWS IoT...")
        iot_client.disconnect()
        print("✅ Disconnected from AWS IoT Core")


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

"""
    This function creates returns db object to work with session-
    when finished, db session is closed. 
"""



# ... REST OF YOUR ROUTES REMAIN THE SAME ...


"""
 AQUI VA EL CRUD DEL USER
"""

## post user
@app.post("/api/user", response_model=dict)
def create_user_endpoint(user: UserRequest, db: Session = Depends(get_db)):
    try:
        create_user(user, db)
        return {"msg": "usuari creat correctament"}
    except Exception:
        return {"msg": "No s'ha pogut crear usuari"}

## get user by id
@app.get("/api/user/id}", response_model=UserResponse)
def get_user_by_id_endpoint(id: int, db: Session = Depends(get_db)):
    user = get_user_by_id(id, db)
    return user

## get alumnes
@app.get("/api/user/alumnes", response_model=list[UserResponse])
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
@app.delete("/api/user/{id}", response_model=dict)
def delete_user(id: int, db: Session = Depends(get_db)):
    stmt = select(User).where(User.tipus == "professor")

    user = db.exec(stmt).first()

    db.delete(user)

    db.commit()

    return {"msg": f"user {user} deleted successfully"}


@app.get("/api/users")
def get_users(db: Session = Depends(get_db)):
    return get_users
"""
CRUD MODUL
"""
@app.get("/moduls", response_model=list[Modul])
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

@app.get("/api/registre/usuari/{id}", response_model=list[dict])
async def read_registre_by_id(id: int, db: Session = Depends(get_db)):
    result = Registre_service.get_registres_by_id_usuari(id, db)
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