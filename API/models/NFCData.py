from sqlmodel import SQLModel, Field

"""
    AWS IoT messages will be transmitted through this format and then reutilised to register users
    
    -> extract usr_id.. this is the usr_id -> register automatically 
"""

class NFCData(SQLModel, table=True):
    usr_id: str | None = Field(default= None, primary_key=True)
    device_id: str
    timestamp: float



