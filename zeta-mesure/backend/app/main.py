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
from app.controllers.operation_controller import operation_bp
from app.controllers.weighing_controller import weighing_bp
from app.controllers.command_controller import command_bp
from app.controllers.dispatch_controller import dispatch_bp
from app.controllers.alert_controller import alert_bp
from app.controllers.reconciliation_controller import reconciliation_bp
from app.controllers.ai_controller import ai_bp
from app.controllers.threshold_controller import threshold_bp
from app.controllers.stock_controller import stock_bp
from app.controllers.transport_incident_controller import transport_incident_bp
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
    app.register_blueprint(operation_bp)
    app.register_blueprint(weighing_bp)
    app.register_blueprint(command_bp)
    app.register_blueprint(dispatch_bp)
    app.register_blueprint(alert_bp)
    app.register_blueprint(reconciliation_bp)
    app.register_blueprint(ai_bp)
    app.register_blueprint(threshold_bp)
    app.register_blueprint(stock_bp)
    app.register_blueprint(transport_incident_bp)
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