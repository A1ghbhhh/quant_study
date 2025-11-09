from flask import render_template, redirect, url_for, flash
from . import main
from . import errors  # 导入错误处理
from .. import db
from ..models import Student_Info, Major
from ..forms import NameForm, EditForm
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField
from wtforms.validators import DataRequired
from flask_login import login_required, current_user

@main.route('/', methods=['GET', 'POST'])
def index():
    studs = Student_Info.query.all()
    majors = Major.query.all()
    return render_template('index.html', studs=studs, majors=majors)

@main.route("/new", methods=['GET', 'POST'])
@login_required
def new_stud():
    # 权限控制
    if current_user.role != 'admin':
        flash('您没有权限执行此操作')
        return redirect(url_for('main.index'))

    form = NameForm()
    form.major.choices = [(m.id, m.major_name) for m in Major.query.order_by('major_name').all()]

    if form.validate_on_submit():
        newstud = Student_Info(student_id=form.id.data,
                             student_name=form.name.data,
                             major=Major.query.get(form.major.data))
        db.session.add(newstud)
        db.session.commit()
        flash("a new student record is saved")
        return redirect(url_for('main.index'))
    return render_template("new_student.html", form=form)

@main.route('/edit_stud/<int:student_id>', methods=['GET', 'POST'])
@login_required
def edit_stud(student_id):
    # 权限控制
    if current_user.role != 'admin':
        flash('您没有权限执行此操作')
        return redirect(url_for('main.index'))

    student = Student_Info.query.get_or_404(student_id)
    form = EditForm()
    form.major.choices = [(m.id, m.major_name) for m in Major.query.order_by('major_name').all()]
    
    if form.validate_on_submit():
        student.student_name = form.name.data
        student.major = Major.query.get(form.major.data)
        db.session.commit()
        flash('学生信息已更新')
        return redirect(url_for('main.index'))
    
    # 预填充表单数据
    form.name.data = student.student_name
    form.major.data = student.major_id
    return render_template('edit_student.html', form=form, student=student)

@main.route('/del_stud/<int:student_id>')
@login_required
def del_stud(student_id):
    # 权限控制
    if current_user.role != 'admin':
        flash('您没有权限执行此操作')
        return redirect(url_for('main.index'))

    student = Student_Info.query.get_or_404(student_id)
    db.session.delete(student)
    db.session.commit()
    flash('学生信息已删除')
    return redirect(url_for('main.index'))

@main.route('/filter_by_major/<int:major_id>')
@login_required
def filter_by_major(major_id):
    major = Major.query.get_or_404(major_id)
    studs = Student_Info.query.filter_by(major_id=major_id).all()
    majors = Major.query.all()
    return render_template('index.html', studs=studs, majors=majors, selected_major=major.major_name)

# 专业表单定义
class MajorForm(FlaskForm):
    major_name = StringField('专业名称', validators=[DataRequired()])
    submit = SubmitField('提交')

@main.route('/majors')
@login_required
def majors():
    majors = Major.query.all()
    # 统计每个专业的学生数量
    major_stats = []
    for major in majors:
        student_count = Student_Info.query.filter_by(major_id=major.id).count()
        major_stats.append({'major': major, 'count': student_count})
    return render_template('majors.html', major_stats=major_stats)

@main.route('/new_major', methods=['GET', 'POST'])
@login_required
def new_major():
    # 权限控制
    if current_user.role != 'admin':
        flash('您没有权限执行此操作')
        return redirect(url_for('main.majors'))
    
    form = MajorForm()
    
    if form.validate_on_submit():
        # 检查专业名称是否已存在
        if Major.query.filter_by(major_name=form.major_name.data).first():
            flash('专业名称已存在')
            return redirect(url_for('main.new_major'))
        
        major = Major(major_name=form.major_name.data)
        db.session.add(major)
        db.session.commit()
        flash('专业已添加')
        return redirect(url_for('main.majors'))
    
    return render_template('new_major.html', form=form)