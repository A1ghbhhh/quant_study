from app import create_app, db  # 导入应用工厂和数据库实例
from app.models import User, Student_Info, Major  # 确保导入所有模型

print("开始初始化数据库...")
app = create_app()  # 初始化应用

with app.app_context():  # 激活应用上下文
    print("创建数据库表...")
    db.create_all()  # 自动创建所有模型对应的表
    print("数据库表创建成功！")

print("数据库初始化完成。")