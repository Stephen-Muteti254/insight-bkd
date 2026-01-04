class User(db.Model):
    id = db.Column(UUID, primary_key=True, default=uuid4)
    email = db.Column(db.String, unique=True, nullable=False)
    password_hash = db.Column(db.String)
    name = db.Column(db.String)
    email_verified = db.Column(db.Boolean, default=False)

    status = db.Column(db.Enum(
        "unverified",
        "pending_application",
        "pending_review",
        "approved",
        "rejected",
        name="user_status"
    ), default="unverified")

    balance = db.Column(db.Numeric(10, 2), default=0)
    pending_balance = db.Column(db.Numeric(10, 2), default=0)

    created_at = db.Column(db.DateTime, server_default=db.func.now())

class Survey(db.Model):
    id = db.Column(UUID, primary_key=True, default=uuid4)
    title = db.Column(db.String)
    topic = db.Column(db.String)
    description = db.Column(db.Text)

    duration_minutes = db.Column(db.Integer)
    rate_per_minute = db.Column(db.Numeric(5, 2))
    reward = db.Column(db.Numeric(6, 2))  # STORED

    slots_total = db.Column(db.Integer)
    slots_taken = db.Column(db.Integer, default=0)

    expires_at = db.Column(db.DateTime)
    external_url = db.Column(db.String)

class SurveySession(db.Model):
    id = db.Column(UUID, primary_key=True, default=uuid4)
    user_id = db.Column(UUID, db.ForeignKey("user.id"))
    survey_id = db.Column(UUID, db.ForeignKey("survey.id"))

    started_at = db.Column(db.DateTime, server_default=db.func.now())
    expires_at = db.Column(db.DateTime)
    completed_at = db.Column(db.DateTime)

    status = db.Column(db.Enum(
        "started", "completed", "expired", name="session_status"
    ))

    reward = db.Column(db.Numeric(6, 2))

class Transaction(db.Model):
    id = db.Column(UUID, primary_key=True, default=uuid4)
    user_id = db.Column(UUID, db.ForeignKey("user.id"))
    type = db.Column(db.Enum("earning", "withdrawal"))
    amount = db.Column(db.Numeric(10, 2))
    status = db.Column(db.Enum("pending", "paid", "failed"))
    title = db.Column(db.String)
    created_at = db.Column(db.DateTime, server_default=db.func.now())
