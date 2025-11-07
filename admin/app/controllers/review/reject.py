from flask import redirect, url_for, flash, request
from app.controllers.review import review_bp
from app.database.models.review import Review


@review_bp.route("/<int:review_id>/reject", methods=["POST"])
def reject(review_id: int):
    """
    Rechaza una reseña pendiente con un motivo
    """
    try:
        review = Review.find_by_id(review_id)

        if not review:
            flash("Reseña no encontrada", "error")
            return redirect(url_for("review.index"))

        if not review.is_pending():
            flash("Solo se pueden rechazar reseñas pendientes", "warning")
            return redirect(url_for("review.index"))

        reason = request.form.get('rejection_reason', '').strip()

        if not reason:
            flash("Debe proporcionar un motivo de rechazo", "error")
            return redirect(url_for("review.index"))

        review.reject(reason)
        flash(f"Reseña de {review.get_user_name()} rechazada", "success")

    except ValueError as e:
        flash(str(e), "error")
    except Exception as e:
        flash(f"Error al rechazar la reseña: {str(e)}", "error")

    return redirect(url_for("review.index"))