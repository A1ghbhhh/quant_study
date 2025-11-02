from flask import Flask, render_template, redirect, url_for, request, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash

# 1. 初始化应用
app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'  # 替换为随机字符串（生产环境需保密）
# 原 SQLite 配置（需注释或删除）
# app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///student_system.db'

# 新 MySQL 配置（需根据你的 MySQL 环境修改参数）
# 新 MySQL 配置（直接复制使用，无需修改其他内容）
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:gcy666888@localhost:3306/student_system?charset=utf8mb4'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# 2. 初始化Flask-Login（任务一-2）
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'  # 未登录时重定向的页面

# 3. 定义数据模型（任务一-1、任务五-1）
class User(UserMixin, db.Model):  # 继承UserMixin，Flask-Login必备
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    role = db.Column(db.String(20), default='guest')  # 任务五：角色字段（admin/guest）

class Student(db.Model):  # 学生模型（原有基础上保留）
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    grade = db.Column(db.String(50), nullable=False)

# 4. 用户加载回调函数（任务一-3）
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# 5. 任务二：用户注册功能
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        confirm_pwd = request.form['confirm_pwd']
        
        # 后端验证（任务二-4）
        if password != confirm_pwd:
            flash('两次密码不一致！')
            return redirect(url_for('register'))
        if User.query.filter_by(username=username).first():
            flash('用户名已被注册！')
            return redirect(url_for('register'))
        
        # 密码哈希加密（任务二-3）
        password_hash = generate_password_hash(password, method='pbkdf2:sha256')
        new_user = User(username=username, password_hash=password_hash)
        db.session.add(new_user)
        db.session.commit()
        
        flash('注册成功！请登录')
        return redirect(url_for('login'))
    return render_template('register.html')

# 6. 任务三：用户登录与登出功能
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        remember = True if request.form.get('remember') else False  # 可选：记住我功能
        
        # 后端验证（任务三-4）
        user = User.query.filter_by(username=username).first()
        if not user or not check_password_hash(user.password_hash, password):
            flash('用户名或密码错误！')
            return redirect(url_for('login'))
        
        # 登录并记住用户（任务三-5）
        login_user(user, remember=remember)
        return redirect(url_for('index'))  # 登录后跳转到学生列表页
    return render_template('login.html')

@app.route('/logout')
@login_required  # 必须登录才能登出
def logout():
    logout_user()  # 清除登录状态（任务三-6）
    return redirect(url_for('login'))

# 7. 任务四：页面访问控制 + 学生核心功能
# 学生列表页（任务五：前端权限控制）
@app.route('/')
def index():
    students = Student.query.all()
    return render_template('index.html', students=students)

# 新增学生页（受保护，仅登录用户访问）
@app.route('/new', methods=['GET', 'POST'])
@login_required  # 任务四-1：访问控制
def new_student():
    # 任务五-3：后端权限加固（仅admin可访问）
    if current_user.role != 'admin':
        flash('无权限操作！')
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        new_stu = Student(
            name=request.form['name'],
            age=request.form['age'],
            grade=request.form['grade']
        )
        db.session.add(new_stu)
        db.session.commit()
        return redirect(url_for('index'))
    return render_template('new.html')

# 编辑学生页（受保护）
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_student(id):
    if current_user.role != 'admin':
        flash('无权限操作！')
        return redirect(url_for('index'))
    
    student = Student.query.get_or_404(id)
    if request.method == 'POST':
        student.name = request.form['name']
        student.age = request.form['age']
        student.grade = request.form['grade']
        db.session.commit()
        return redirect(url_for('index'))
    return render_template('edit.html', student=student)

# 删除学生操作（受保护）
@app.route('/delete/<int:id>')
@login_required
def delete_student(id):
    if current_user.role != 'admin':
        flash('无权限操作！')
        return redirect(url_for('index'))
    
    student = Student.query.get_or_404(id)
    db.session.delete(student)
    db.session.commit()
    return redirect(url_for('index'))

# 8. 创建数据库（首次运行时执行）
with app.app_context():
    db.create_all()
    # 可选：添加测试管理员账号（username: admin, password: 123456）
    if not User.query.filter_by(username='admin').first():
        admin_pwd_hash = generate_password_hash('123456', method='pbkdf2:sha256')
        admin = User(username='admin', password_hash=admin_pwd_hash, role='admin')
        db.session.add(admin)
        db.session.commit()

if __name__ == '__main__':
    app.run(debug=True)