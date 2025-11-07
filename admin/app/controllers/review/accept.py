from flask import redirect, url_for, flash
from app.controllers.review import review_bp
from app.database.models.review import Review


@review_bp.route("/<int:review_id>/accept", methods=["POST"])
def accept(review_id: int):
    """
    Acepta una reseña pendiente
    """
    try:
        review = Review.find_by_id(review_id)

        if not review:
            flash("Reseña no encontrada", "error")
            return redirect(url_for("review.index"))

        if not review.is_pending():
            flash("Solo se pueden aceptar reseñas pendientes", "warning")
            return redirect(url_for("review.index"))

        review.accept()
        flash(f"Reseña de {review.get_user_name()} aceptada exitosamente", "success")

    except Exception as e:
        flash(f"Error al aceptar la reseña: {str(e)}", "error")

    return redirect(url_for("review.index"))