from flask import Flask, render_template
from extensions import db, bcrypt, login_manager
import os

def create_app():
    app = Flask(__name__)
    
    # Configuration
    app.config['SECRET_KEY'] = 'your_secret_key_here' # TODO: Change this in production
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///volunteer_system.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # Init extensions with app
    db.init_app(app)
    bcrypt.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'

    # Import models to ensure they are registered with SQLAlchemy
    with app.app_context():
        # Import all models here so SQLAlchemy knows about them
        from models import User, Event, EventApplication, Attendance, EventRating, CertificateRequest
        db.create_all()

    # Register Blueprints
    from routes.auth import auth
    from routes.main import main
    from routes.admin import admin
    from routes.volunteer import volunteer
    
    app.register_blueprint(auth)
    app.register_blueprint(main)
    app.register_blueprint(admin)
    app.register_blueprint(volunteer)

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
