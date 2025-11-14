from flask import Blueprint

api_feature_flags_bp = Blueprint('api_feature_flags', __name__, url_prefix='/api/feature-flags')

from admin.app.controllers.api.feature_flags.maintenance_mode import maintenance_mode_status