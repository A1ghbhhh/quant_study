from flask import Flask,render_template,session,redirect,url_for
from flask_bootstrap import Bootstrap
from flask_sqlalchemy import SQLAlchemy
app = Flask(__name__)
app.config['SECRET_KEY']='test'
app.config['SQLALCHEMY_DATABASE_URI']='mysql+pymysql://root:123456@localhost:3306/leng'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS']=True
db=SQLAlchemy(app)
class Student_Info(db.Model):
    __tablename__='student_info'
    student_id = db.Column(db.Integer,primary_key=True)
    student_name = db.Column(db.Text)
if __name__=='__main__':
    app.run()
