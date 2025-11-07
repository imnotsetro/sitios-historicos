from flask import jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.controllers.api.auth import api_auth_bp
from app.database.models import PublicUser


@api_auth_bp.get("/user")
@jwt_required()
def user():
   current_user = get_jwt_identity()
   user = PublicUser.find_by_id(current_user)
   response = jsonify(user.to_dict())
   return response, 200