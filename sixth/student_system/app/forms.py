from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField, SelectField
from wtforms.validators import DataRequired, Length, EqualTo, ValidationError
from .models import User, Student_Info

class LoginForm(FlaskForm):
    username = StringField('用户名', validators=[DataRequired()])
    password = PasswordField('密码', validators=[DataRequired()])
    remember_me = BooleanField('记住我')
    submit = SubmitField('登录')

class RegistrationForm(FlaskForm):
    username = StringField('用户名', validators=[DataRequired(), Length(1, 64)])
    password = PasswordField('密码', validators=[DataRequired()])
    password2 = PasswordField(
        '确认密码', validators=[DataRequired(), EqualTo('password', message='两次输入的密码必须一致')])
    submit = SubmitField('注册')

    def validate_username(self, field):
        if User.query.filter_by(username=field.data).first():
            raise ValidationError('用户名已被使用')

class NameForm(FlaskForm):
    id = StringField('学号', validators=[DataRequired()])
    name = StringField('姓名', validators=[DataRequired()])
    major = SelectField('专业', coerce=int, validators=[DataRequired()])
    submit = SubmitField('添加')

    def validate_id(self, field):
        if Student_Info.query.filter_by(student_id=field.data).first():
            raise ValidationError('学号已存在')

class EditForm(FlaskForm):
    name = StringField('姓名', validators=[DataRequired()])
    major = SelectField('专业', coerce=int, validators=[DataRequired()])
    submit = SubmitField('更新')