from flask import render_template, redirect, url_for, flash
from app.controllers.review import review_bp
from app.database.models.review import Review


@review_bp.route("/<int:review_id>", methods=["GET"])
def show(review_id: int):
    """
    Muestra el detalle completo de una reseña
    """
    review = Review.find_by_id(review_id)

    if not review:
        flash("Reseña no encontrada", "error")
        return redirect(url_for("review.index"))

    return render_template("review/show.html", review=review)