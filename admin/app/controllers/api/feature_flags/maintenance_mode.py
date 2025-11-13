from app.controllers.api.feature_flags import api_feature_flags_bp


@api_feature_flags_bp.get("/maintenance-mode")
def maintenance_mode_status():
    """
    Returns the current status of the maintenance mode feature flag.
    """
    # Assuming we have a FeatureFlag model with a method to get the status
    from admin.app.database.models import FeatureFlag

    maintenance_mode_flag = FeatureFlag.get_maintenance_message("portal_maintenance_mode")

    return {
        "active": maintenance_mode_flag is not None,
        "message": maintenance_mode_flag,
    }