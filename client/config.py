### This file contains all the aws iot connection information
import os
from dotenv import load_dotenv

load_dotenv() ## load from env file

class Config:
    AWS_IOT_ENDPOINT = os.getenv("AWS_IOT_ENDPOINT")
    AWS_CERT_CA = os.getenv("AWS_CERT_CA")
    AWS_CERT_CRT = os.getenv("AWS_CERT_CRT")
    AWS_CERT_PRIVATE = os.getenv("AWS_CERT_PRIVATE")

config = Config()

