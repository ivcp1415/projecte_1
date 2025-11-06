from sqlmodel import SQLModel, create_engine, Session, select, delete, update
from dotenv import load_dotenv
import os

from starlette.middleware.cors import CORSMiddleware

from models.Product import Product, ProductRequest, ProductResponse, ProductResponsePartial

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


"""
    CRUD REGISTRE
"""
