# from sqlmodel import Session, select
# from datetime import datetime, date
# from models import Usuari, Registre, Acces, Alumne, Professor
# import logging

# logger = logging.getLogger(__name__)


# class RegistreService:
#     def __init__(self, engine):
#         self.engine = engine

#     def process_nfc_scan(self, nfc_data: dict) -> bool:
#         """
#         Process NFC scan and create Registre automatically
#         Returns: True if successful, False otherwise
#         """
#         try:
#             with Session(self.engine) as db:
#                 # Find user by tag_id
#                 user = db.exec(
#                     select(Usuari).where(Usuari.tag_id == nfc_data['tag_id'])
#                 ).first()

#                 if not user:
#                     logger.warning(f"User not found with tag_id: {nfc_data['tag_id']}")
#                     return False

#                 # Check zone access if zona_id provided
#                 # zona_id = nfc_data.get('zona_id')
#                 # if zona_id and not self._has_zone_access(db, user.id, zona_id):
#                 #     logger.warning(f"User {user.nom} doesn't have access to zone {zona_id}")
#                 #     return False

#                 # Create registration
#                 registre = self._create_registre(db, user, nfc_data)
#                 db.add(registre)
#                 db.commit()
#                 db.refresh(registre)

#                 logger.info(f"✅ Created Registre for {user.nom} - ID: {registre.id}")
#                 return True

#         except Exception as e:
#             logger.error(f"❌ Failed to create Registre: {e}")
#             return False

#     ## no zone access for the moment
#     # def _has_zone_access(self, db: Session, user_id: int, zona_id: int) -> bool:
#     #     """Check if user has access to the specified zone"""
#     #     access = db.exec(
#     #         select(Acces).where(
#     #             Acces.id_usuari == user_id,
#     #             Acces.id_zona == zona_id
#     #         )
#     #     ).first()
#     #     return access is not None

#     def _create_registre(self, db: Session, user: Usuari, nfc_data: dict) -> Registre:
#         """Create a Registre object from NFC data"""
#         current_time = datetime.now()

#         # Determine user type
#         id_alumne, id_professor = self._get_user_type(db, user.id)

#         return Registre(
#             dia=current_time.date(),
#             hora=current_time.strftime("%H:%M:%S"),
#             present=True,
#             id_alumne=id_alumne,
#             id_professor=id_professor,
#             id_modul=nfc_data.get('modul_id'),
#             id_usuari=user.id
#         )


#     def _get_user_type(self, db: Session, user_id: int) -> tuple:
#         """Determine if user is alumne or professor"""
#         alumne = db.exec(select(Alumne).where(Alumne.id == user_id)).first()
#         professor = db.exec(select(Professor).where(Professor.id == user_id)).first()

#         id_alumne = user_id if alumne else None
#         id_professor = user_id if professor else None

#         return id_alumne, id_professor

#     def get_user_by_tag(self, tag_id: str) -> Usuari | None:
#         """Get user by NFC tag ID"""
#         with Session(self.engine) as db:
#             return db.exec(select(Usuari).where(Usuari.tag_id == tag_id)).first()

#     def get_today_registres(self, user_id: int) -> list:
#         """Get today's registrations for a user"""
#         today = date.today()
#         with Session(self.engine) as db:
#             statement = select(Registre).where(
#                 Registre.id_usuari == user_id,
#                 Registre.dia == today
#             ).order_by(Registre.hora.desc())
#             return db.exec(statement).all()