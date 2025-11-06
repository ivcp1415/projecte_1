from contextlib import asynccontextmanager

from sqlmodel import SQLModel, create_engine, Session, select, delete, update
from dotenv import load_dotenv
import os

from starlette.middleware.cors import CORSMiddleware
from fastapi import FastAPI
from models.Product import Product, ProductRequest, ProductResponse, ProductResponsePartial

from projecte_1.client import pubsub


# 👇 AFEGIR LIFESPAN PER GESTIONAR LA CONNEXIÓ IOT
@asynccontextmanager
async def lifespan(app: FastAPI):
    global registre_service, iot_client

    # Startup - Inicialitzar i connectar
    registre_service = RegistreService(engine)
    iot_client = pubsub.create_iot_client(registre_service)

    print("🔄 Connectant a AWS IoT...")
    iot_client.connect()  # 👈 AQUESTA ÉS LA LÍNIA MÉS IMPORTANT!
    print("✅ Connectat a AWS IoT Core")

    yield

    # Shutdown - Desconnectar
    print("🔌 Desconnectant de AWS IoT...")
    iot_client.disconnect()
    print("✅ Desconnectat de AWS IoT Core")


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


"""
    CRUD REGISTRE
"""
