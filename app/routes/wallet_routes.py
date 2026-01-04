from app.services.paypal_service import send_payout

bp = Blueprint("wallet", __name__, url_prefix="/api/wallet")


@bp.post("/withdraw")
@jwt_required()
def withdraw():
    user = User.query.get(get_jwt_identity())
    data = request.json

    if user.balance < data["amount"]:
        return error_response("FORBIDDEN", "Insufficient balance", 403)

    send_payout(data["paypalEmail"], data["amount"])

    user.balance -= data["amount"]

    db.session.add(Transaction(
        user_id=user.id,
        amount=data["amount"],
        type="withdrawal",
        status="paid",
        title="PayPal Withdrawal"
    ))

    db.session.commit()

    return {
        "success": True,
        "data": {
            "amount": data["amount"],
            "newBalance": float(user.balance)
        }
    }, 201
