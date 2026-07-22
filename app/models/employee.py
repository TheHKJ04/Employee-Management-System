from datetime import date
from app.models import db

class Employee(db.Model):
    __tablename__= "employees"

    id=db.Column(
        db.Integer,
        primary_key=True
    )
    name=db.Column(
        db.String(100),
        nullable=False
    )
    email=db.Column(
        db.String(100),
        unique=True,
        nullable=False
    )
    salary=db.Column(
        db.Float,
        nullable=False
    )
    department=db.Column(
        db.String(100),
        nullable=False
    )
    position=db.Column(
        db.String(100),
        nullable=False,
        default="Employee"
    )
    date_of_joining=db.Column(
        db.Date,
        nullable=False,
        default=date.today
    )
    status=db.Column(
        db.String(20),
        nullable=False,
        default="Active"
    )

    def __repr__(self):
        return f"Employee Name: {self.name}"