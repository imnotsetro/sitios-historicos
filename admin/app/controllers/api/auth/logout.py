from flask import jsonify
from flask_jwt_extended import jwt_required, unset_jwt_cookies

from app.controllers.api.auth import api_auth_bp


@api_auth_bp.get('/logout')
@jwt_required( )
def logout():
    response = jsonify()
    unset_jwt_cookies(response)
    return response, 200