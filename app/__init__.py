from flask import Flask
from .extensions import db, jwt
from .errors import register_error_handlers
from config import Config

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    jwt.init_app(app)

    from .routes import (
        auth_routes,
        survey_routes,
        wallet_routes,
        application_routes,
        settings_routes,
        dashboard_routes
    )

    app.register_blueprint(auth_routes.bp)
    app.register_blueprint(survey_routes.bp)
    app.register_blueprint(wallet_routes.bp)
    app.register_blueprint(application_routes.bp)
    app.register_blueprint(settings_routes.bp)
    app.register_blueprint(dashboard_routes.bp)

    register_error_handlers(app)
    return app
