class Config:

    SECRET_KEY = "sha256"

    SQLALCHEMY_DATABASE_URI = "mysql+pymysql://root:newpassword@localhost:3306/employee_db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    APP_NAME = "Employee Management System"
    UPLOAD_FOLDER = "uploads"
    API_KEY = "12341asdasd"
    DEBUG = True

    ADMIN_EMAIL = "admin@ems.com"
    ADMIN_PASSWORD = "admin123"

    