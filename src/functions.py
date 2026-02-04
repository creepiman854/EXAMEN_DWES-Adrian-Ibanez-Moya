from flask_jwt_extended import create_access_token
import requests


def crear_token(data):
    return create_access_token(identity=data)


def get_data(endpoint):
    res = requests.get(endpoint)
    data = res.json()
    return data["items"]
