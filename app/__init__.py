from flask import Flask
from config import Config

from app.routes.employee import employee_bp
from app.routes.department import department_bp
from app.routes.home import home_bp
from app.routes.auth import auth_bp

from app.models import db

from flask_migrate import Migrate
from sqlalchemy import inspect

migrate=Migrate()

def create_app(test_config=None):
    app=Flask(__name__)

    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    db.init_app(app)

    migrate.init_app(app,db)

    app.register_blueprint(home_bp)
    app.register_blueprint(employee_bp)
    app.register_blueprint(department_bp)
    app.register_blueprint(auth_bp)

    with app.app_context():
        db.create_all()
        ensure_employee_columns(app)

    return app


def ensure_employee_columns(app):
    inspector = inspect(db.engine)
    columns = {column['name'] for column in inspector.get_columns('employees')}

    if 'password_hash' not in columns:
        db.session.execute(db.text('ALTER TABLE employees ADD COLUMN password_hash VARCHAR(255) NULL'))
        db.session.execute(db.text('UPDATE employees SET password_hash = "" WHERE password_hash IS NULL'))
    if 'position' not in columns:
        db.session.execute(db.text('ALTER TABLE employees ADD COLUMN position VARCHAR(100) NULL'))
        db.session.execute(db.text('UPDATE employees SET position = "Employee" WHERE position IS NULL'))
    if 'date_of_joining' not in columns:
        db.session.execute(db.text('ALTER TABLE employees ADD COLUMN date_of_joining DATE NULL'))
        db.session.execute(db.text('UPDATE employees SET date_of_joining = CURRENT_DATE WHERE date_of_joining IS NULL'))
    if 'status' not in columns:
        db.session.execute(db.text('ALTER TABLE employees ADD COLUMN status VARCHAR(20) NULL'))
        db.session.execute(db.text('UPDATE employees SET status = "Active" WHERE status IS NULL'))

    db.session.commit()

