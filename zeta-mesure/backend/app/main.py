from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager

from sqlalchemy import text

from app.config.config import Config
from app.db.database import db

from app.models.role import Role
from app.models.user import User
from app.controllers.auth_controller import auth_bp
from app.controllers.user_controller import user_bp
from app.controllers.client_controller import client_bp
from app.controllers.vehicle_controller import vehicle_bp
from app.controllers.section_controller import section_bp
from app.controllers.product_controller import product_bp
def create_app():

    app = Flask(__name__)

    app.config.from_object(Config)

    db.init_app(app)

    JWTManager(app)

    CORS(
        app,
        resources={
            r"/api/*": {
                "origins": "http://localhost:4200"
            }
        }
    )

    app.register_blueprint(auth_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(client_bp)
    app.register_blueprint(vehicle_bp)
    app.register_blueprint(section_bp)
    app.register_blueprint(product_bp)
    @app.get("/health")
    def health():

        return jsonify({
            "status": "ok",
            "message": "ZETA-MESURE API is running"
        })

    @app.get("/health/db")
    def database_health():

        try:

            result = db.session.execute(
                text("SELECT USER FROM dual")
            )

            username = result.scalar()

            return jsonify({
                "status": "ok",
                "database_user": username
            })

        except Exception as error:

            return jsonify({
                "status": "error",
                "message": str(error)
            }), 500

    return app


app = create_app()


if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )