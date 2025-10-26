from flask import Flask,render_template,session,redirect,url_for,flash
from flask_bootstrap import Bootstrap
from flask_wtf import FlaskForm
from wtforms import StringField,SubmitField,IntegerField
from wtforms.validators import DataRequired
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SECRET_KEY']='test'
app.config['SQLALCHEMY_DATABASE_URI']='mysql+pymysql://root:123456@localhost:3306/leng'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS']=True
db=SQLAlchemy(app)
bootstrap=Bootstrap(app)
class Student_Info(db.Model):
    __tablename__='student_info'
    student_id = db.Column(db.Integer,primary_key=True)
    student_name = db.Column(db.Text)
class NameForm(FlaskForm):
    id = IntegerField('Id')
    name = StringField('Name?',validators=[DataRequired()])
    submit = SubmitField('Submit')
class EditForm(NameForm):
    submit = SubmitField("Edit")
class DeleteForm(FlaskForm):
    submit = SubmitField("Delete")
@app.route("/",methods=['GET','POST'])
def index():
    studs = Student_Info.query.all()
    return render_template('index.html',studs=studs)
@app.route("/new",methods=['GET','POST'])
def new_stud():
    form = NameForm()
    if form.validate_on_submit():
        id = form.id.data
        name=form.name.data
        newstud = Student_Info(student_id=id,student_name=name)
        db.session.add(newstud)
        db.session.commit()
        flash("a new student record is saved")
        return redirect(url_for('index'))
    return render_template("new_student.html",form=form)
@app.route("/edit/<int:stu_id>",methods=["GET","POST"])
def edit_stud(stu_id):
    form=EditForm()
    stud = Student_Info.query.get(stu_id)
    if form.validate_on_submit():
        stud.student_id=form.id.data
        stud.student_name = form.name.data
        db.session.commit()
        flash('The record is updated')
        return redirect(url_for('index'))
    form.id.data=stud.student_id
    form.name.data = stud.student_name
    return render_template('edit_info.html',form=form)
@app.route("/delete/<int:stud_id>",methods=["GET","POST"])
def del_stud(stud_id):
    stud = Student_Info.query.get(stud_id)
    db.session.delete(stud)
    db.session.commit()
    flash('Delete 1 student')
    return redirect(url_for('index'))
if __name__=='__main__':
    app.run()
