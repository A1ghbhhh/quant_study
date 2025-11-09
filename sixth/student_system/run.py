from app import create_app, db
from app.models import User, Student_Info, Major

app = create_app()

# 添加shell上下文，方便调试
@app.shell_context_processor
def make_shell_context():
    return dict(db=db, User=User, Student_Info=Student_Info, Major=Major)

if __name__ == '__main__':
    # 修改为禁用调试器但保持调试模式，解决资源加载问题
    app.run(host='127.0.0.1', port=5000, debug=True, use_debugger=False)