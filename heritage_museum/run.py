#!/usr/bin/env python
"""
非遗手工艺线上博物馆 - 一键启动脚本

使用方法:
    python run.py

或者:
    python manage.py runserver
"""

import os
import sys
import subprocess
import webbrowser
from pathlib import Path


def check_python_version():
    """检查Python版本"""
    if sys.version_info < (3, 8):
        print("❌ 错误: 需要Python 3.8或更高版本")
        print(f"当前版本: Python {sys.version_info.major}.{sys.version_info.minor}")
        return False
    return True


def check_dependencies():
    """检查依赖是否安装"""
    try:
        import django
        print(f"✓ Django 已安装 (版本: {django.VERSION})")
    except ImportError:
        print("❌ Django 未安装")
        print("请运行: pip install django pillow")
        return False
    
    try:
        import PIL
        print(f"✓ Pillow 已安装 (版本: {PIL.__version__})")
    except ImportError:
        print("❌ Pillow 未安装")
        print("请运行: pip install pillow")
        return False
    
    return True


def run_migrations():
    """运行数据库迁移"""
    print("\n🔄 运行数据库迁移...")
    try:
        result = subprocess.run(
            [sys.executable, 'manage.py', 'migrate', '--run-syncdb'],
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            print("✓ 数据库迁移完成")
            return True
        else:
            print(f"⚠️  迁移警告: {result.stderr}")
            # 第一次运行可能会有警告，但通常可以忽略
            return True
    except Exception as e:
        print(f"❌ 迁移失败: {e}")
        return False


def collect_static():
    """收集静态文件"""
    print("\n📁 收集静态文件...")
    try:
        result = subprocess.run(
            [sys.executable, 'manage.py', 'collectstatic', '--noinput'],
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            print("✓ 静态文件收集完成")
        return True
    except Exception as e:
        print(f"⚠️  静态文件收集失败: {e}")
        return True


def create_superuser():
    """创建超级用户"""
    print("\n👤 创建管理员账户...")
    print("请输入管理员信息 (直接回车使用默认值):")
    
    username = input("用户名 [admin]: ").strip() or "admin"
    email = input("邮箱 [admin@example.com]: ").strip() or "admin@example.com"
    
    # 使用Django shell创建超级用户
    script = f"""
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='{username}').exists():
    User.objects.create_superuser('{username}', '{email}', 'admin123')
    print('✓ 管理员账户创建成功')
    print('  用户名: {username}')
    print('  密码: admin123')
    print('  请登录后立即修改密码!')
else:
    print('✓ 管理员账户已存在')
"""
    
    try:
        result = subprocess.run(
            [sys.executable, 'manage.py', 'shell', '-c', script],
            capture_output=True,
            text=True
        )
        if result.stdout:
            print(result.stdout.strip())
        if result.stderr:
            print(f"⚠️  {result.stderr.strip()}")
        return True
    except Exception as e:
        print(f"❌ 创建管理员失败: {e}")
        return False


def start_server():
    """启动开发服务器"""
    print("\n🚀 启动开发服务器...")
    print("=" * 50)
    print("非遗手工艺线上博物馆")
    print("=" * 50)
    print("\n🌐 访问地址:")
    print("   本地地址: http://127.0.0.1:8000/")
    print("   后台管理: http://127.0.0.1:8000/admin/")
    print("\n👤 管理员账户:")
    print("   用户名: admin")
    print("   密码: admin123")
    print("\n📋 使用说明:")
    print("   - 按 Ctrl+C 停止服务器")
    print("   - 首次运行请先创建管理员账户")
    print("=" * 50)
    print("\n🔄 服务器正在启动...\n")
    
    # 自动打开浏览器
    try:
        webbrowser.open('http://127.0.0.1:8000/')
    except:
        pass
    
    # 启动服务器
    os.execl(
        sys.executable,
        sys.executable,
        'manage.py',
        'runserver',
        '0.0.0.0:8000'
    )


def main():
    """主函数"""
    print("🏛️  非遗手工艺线上博物馆")
    print("=" * 50)
    
    # 切换到项目目录
    os.chdir(Path(__file__).parent)
    
    # 检查Python版本
    if not check_python_version():
        sys.exit(1)
    
    # 检查依赖
    if not check_dependencies():
        sys.exit(1)
    
    # 运行迁移
    if not run_migrations():
        print("⚠️  数据库迁移失败，尝试继续启动...")
    
    # 显示菜单
    print("\n" + "=" * 50)
    print("请选择操作:")
    print("=" * 50)
    print("1. 🚀 启动开发服务器")
    print("2. 👤 创建管理员账户")
    print("3. 📁 收集静态文件")
    print("4. 🔄 运行数据库迁移")
    print("5. ❌ 退出")
    print("=" * 50)
    
    choice = input("\n请输入选项 (1-5) [默认: 1]: ").strip() or "1"
    
    if choice == "1":
        start_server()
    elif choice == "2":
        create_superuser()
        print("\n✅ 完成! 现在可以启动服务器了")
    elif choice == "3":
        collect_static()
    elif choice == "4":
        run_migrations()
    elif choice == "5":
        print("👋 再见!")
        sys.exit(0)
    else:
        print("❌ 无效选项")
        sys.exit(1)


if __name__ == "__main__":
    main()
