from flask import jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.controllers.api.auth import api_auth_bp
from app.database.models import PublicUser


@api_auth_bp.get("/user")
@jwt_required(optional=True)
def user():
   current_user = get_jwt_identity()

   if not current_user:
      return jsonify({"user": None}), 200

   user = PublicUser.find_by_id(current_user)
   return jsonify({"user": user.to_dict()}), 200