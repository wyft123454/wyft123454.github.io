"""
程序入口文件
直接运行此文件即可启动图书管理CLI工具
"""

from cli import CLIMenu


def main():
    app = CLIMenu()
    app.run()


if __name__ == "__main__":
    main()
