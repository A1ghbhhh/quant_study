import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'test_secret_key'
    SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:gcy666888@localhost:3306/student_system'
    SQLALCHEMY_TRACK_MODIFICATIONS = False