from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from app.extensions import db
from app.models import Survey, User

bp = Blueprint("admin", __name__, url_prefix="/api/admin")

@bp.post("/surveys")
@jwt_required()
def create_survey():
    data = request.json

    reward = data["durationMinutes"] * data["ratePerMinute"]

    survey = Survey(
        title=data["title"],
        topic=data["topic"],
        description=data["description"],
        duration_minutes=data["durationMinutes"],
        rate_per_minute=data["ratePerMinute"],
        reward=reward,
        slots_total=data["slotsTotal"],
        expires_at=data["expiresAt"],
        external_url=data["externalUrl"]
    )

    db.session.add(survey)
    db.session.commit()

    return {"success": True, "data": {"id": survey.id}}, 201


@bp.post("/release-payments")
@jwt_required()
def release_payments():
    users = User.query.filter(User.pending_balance > 0).all()

    for user in users:
        user.balance += user.pending_balance
        user.pending_balance = 0

    db.session.commit()
    return {"success": True}

