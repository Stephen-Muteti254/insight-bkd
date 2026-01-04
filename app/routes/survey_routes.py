from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime, timedelta
from app.extensions import db
from app.models import User, Survey, SurveySession, Transaction
from app.utils.decorators import approved_user
from app.errors import error_response

bp = Blueprint("surveys", __name__, url_prefix="/api/surveys")

@bp.get("")
@jwt_required()
@approved_user
def list_surveys():
    user_id = get_jwt_identity()
    topic = request.args.get("topic")

    query = Survey.query.filter(
        Survey.expires_at > datetime.utcnow(),
        Survey.slots_taken < Survey.slots_total
    )

    if topic:
        query = query.filter(Survey.topic == topic)

    surveys = query.all()

    return {
        "success": True,
        "data": {
            "surveys": [{
                "id": s.id,
                "title": s.title,
                "topic": s.topic,
                "description": s.description,
                "durationMinutes": s.duration_minutes,
                "reward": float(s.reward),
                "slotsRemaining": s.slots_total - s.slots_taken,
                "expiresAt": s.expires_at.isoformat()
            } for s in surveys]
        }
    }


@bp.post("/<uuid:survey_id>/start")
@jwt_required()
@approved_user
def start_survey(survey_id):
    user_id = get_jwt_identity()
    survey = Survey.query.get_or_404(survey_id)

    if survey.slots_taken >= survey.slots_total:
        return error_response("FORBIDDEN", "No slots remaining", 403)

    existing = SurveySession.query.filter_by(
        user_id=user_id,
        survey_id=survey_id,
        status="started"
    ).first()

    if existing:
        return error_response("FORBIDDEN", "Survey already started", 403)

    survey.slots_taken += 1

    session = SurveySession(
        user_id=user_id,
        survey_id=survey.id,
        expires_at=datetime.utcnow() + timedelta(
            minutes=survey.duration_minutes + 5
        ),
        reward=survey.reward,
        status="started"
    )

    db.session.add(session)
    db.session.commit()

    return {
        "success": True,
        "data": {
            "sessionId": session.id,
            "surveyUrl": survey.external_url,
            "expiresAt": session.expires_at.isoformat(),
            "reward": float(session.reward)
        }
    }


@bp.post("/<uuid:survey_id>/complete")
@jwt_required()
@approved_user
def complete_survey(survey_id):
    user_id = get_jwt_identity()
    payload = request.json

    session = SurveySession.query.filter_by(
        id=payload["sessionId"],
        user_id=user_id,
        survey_id=survey_id,
        status="started"
    ).first_or_404()

    if session.expires_at < datetime.utcnow():
        session.status = "expired"
        db.session.commit()
        return error_response("FORBIDDEN", "Session expired", 403)

    session.status = "completed"
    session.completed_at = datetime.utcnow()

    user = User.query.get(user_id)
    user.pending_balance += session.reward

    db.session.add(Transaction(
        user_id=user.id,
        amount=session.reward,
        type="earning",
        status="pending",
        title=f"Survey: {survey_id}"
    ))

    db.session.commit()

    return {
        "success": True,
        "data": {
            "earned": float(session.reward),
            "newPendingBalance": float(user.pending_balance)
        }
    }


