# 导入项目中的数据库和模型
from app import app, db, Student

# 在Flask应用上下文里执行数据库操作
with app.app_context():
    # 创建3个学生实例（姓名、年龄、年级）
    student1 = Student(name="张三", age=16, grade="高一(1)班")
    student2 = Student(name="李四", age=17, grade="高二(3)班")
    student3 = Student(name="王五", age=15, grade="初一(2)班")
    
    # 将学生添加到数据库会话
    db.session.add(student1)
    db.session.add(student2)
    db.session.add(student3)
    
    # 提交会话（相当于执行SQL插入操作）
    db.session.commit()
    
    print("成功添加3条学生数据！")