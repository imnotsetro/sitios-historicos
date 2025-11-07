from flask import redirect, url_for, flash
from app.controllers.review import review_bp
from app.database.models.review import Review


@review_bp.route("/<int:review_id>/delete", methods=["POST"])
def delete(review_id: int):
    """
    Elimina una reseña
    """
    try:
        review = Review.find_by_id(review_id)

        if not review:
            flash("Reseña no encontrada", "error")
            return redirect(url_for("review.index"))

        user_name = review.get_user_name()
        review.delete()
        flash(f"Reseña de {user_name} eliminada exitosamente", "success")

    except Exception as e:
        flash(f"Error al eliminar la reseña: {str(e)}", "error")

    return redirect(url_for("review.index"))