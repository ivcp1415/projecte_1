from fastapi import Depends
from sqlmodel import Session, select

from models.User import UserRequest, User, UserResponse
from projecte_1.API.main import get_db


def create_user(user: UserRequest, db: Session):
    """
        post user to database
    """
    # sql stmt
    user_val = User.model_validate(user)
    db.add(user_val)
    ##
    db.commit()

def get_user_by_id(id: int, db):
    """
        get user by id
    """
    ## stmt
    smt = select(User).where(User.id == id)

    ## load into buffer
    result = db.exec(smt)

    ## validate result
    return UserResponse.model_validate(result)

def get_alumnes(db: Session):
    """
        returns a list of users of type "alumne"
    """
   # stmt
    stmt = select(User).where(User.tipus == "alumne")
    ## load
    result = db.exec(stmt).all()

    ## validate
    alumnes = []
    for alumne in result:
        try:
            alumne_val = UserResponse.model_validate(alumne)
            alumnes.append(alumne_val)
        except ValueError:
            continue

    ## return result
    return alumnes
def get_professors(db: Session):
    """
        returns a list of users of type "professor"
    """
   # stmt
    stmt = select(User).where(User.tipus == "professors")
    ## load
    result = db.exec(stmt).all()

    ## validate
    alumnes = []
    for alumne in result:
        try:
            alumne_val = UserResponse.model_validate(alumne)
            alumnes.append(alumne_val)
        except ValueError:
            continue

    ## return result
    return alumnes
