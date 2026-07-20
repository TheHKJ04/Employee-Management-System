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
    password=db.Column(
        db.String(100),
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

    def update(self, name, email, password, salary, department):
        self.name = name
        self.email = email
        self.password = password
        self.salary = salary
        self.department = department

    def __repr__(self):
        return f"Employee Name: {self.name}"