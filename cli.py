"""
命令行交互界面模块
提供菜单式CLI交互，封装所有功能的用户操作入口
"""

import sys
from book_manager import BookManager
from search_export import BookSearcher, BookExporter
from exceptions import BookManagerError


class CLIMenu:
    """命令行菜单交互类"""

    def __init__(self):
        self.manager = BookManager()
        self.searcher = BookSearcher(self.manager)
        self.exporter = BookExporter(self.manager)

    def print_header(self):
        """打印程序头部标题"""
        print("\n" + "=" * 50)
        print("       本地图书档案管理工具 v1.0")
        print("=" * 50)

    def print_menu(self):
        """打印主菜单"""
        print("\n【主菜单】请选择操作：")
        print("  1. 查看全部图书")
        print("  2. 新增图书")
        print("  3. 修改图书信息")
        print("  4. 删除图书")
        print("  5. 关键词检索图书")
        print("  6. 按分类筛选")
        print("  7. 按借阅状态筛选")
        print("  8. 标记借出/归还")
        print("  9. 导出图书清单")
        print("  0. 退出程序")
        print("-" * 50)

    def print_book_list(self, books):
        """格式化打印图书列表"""
        if not books:
            print("\n（暂无符合条件的图书）")
            return

        print(f"\n共找到 {len(books)} 本图书：")
        print("-" * 60)
        for book in books:
            print(f"  编号：{book['id']}")
            print(f"  书名：{book['title']}")
            print(f"  作者：{book['author']}  |  分类：{book['category']}")
            if book.get("publisher"):
                print(f"  出版社：{book['publisher']}")
            print(f"  状态：{book['status']}")
            print("-" * 60)

    def input_str(self, prompt, allow_empty=False):
        """安全读取字符串输入"""
        while True:
            value = input(prompt).strip()
            if value or allow_empty:
                return value
            print("  输入不能为空，请重新输入！")

    def input_int(self, prompt):
        """安全读取整数输入"""
        while True:
            try:
                return int(input(prompt).strip())
            except ValueError:
                print("  请输入有效的数字！")

    # ---------- 各功能实现 ----------

    def action_list_all(self):
        """查看全部图书"""
        books = self.manager.get_all_books()
        self.print_book_list(books)

    def action_add(self):
        """新增图书"""
        print("\n【新增图书】")
        title = self.input_str("  请输入书名：")
        author = self.input_str("  请输入作者：")
        category = self.input_str("  请输入分类（默认：未分类）：",
                                  allow_empty=True) or "未分类"
        publisher = self.input_str("  请输入出版社（可选，回车跳过）：",
                                   allow_empty=True)

        try:
            book = self.manager.add_book(title, author, category, publisher)
            print(f"\n✓ 新增成功！图书编号：{book['id']}")
        except BookManagerError as e:
            print(f"\n✗ 新增失败：{e}")

    def action_update(self):
        """修改图书信息"""
        print("\n【修改图书】")
        book_id = self.input_int("  请输入要修改的图书编号：")
        try:
            book = self.manager.get_book_by_id(book_id)
            print(f"  当前书名：{book['title']}")
            print(f"  当前作者：{book['author']}")
            print(f"  当前分类：{book['category']}")
            print("  （直接回车表示不修改该项）")

            new_title = self.input_str("  新书名：", allow_empty=True)
            new_author = self.input_str("  新作者：", allow_empty=True)
            new_category = self.input_str("  新分类：", allow_empty=True)
            new_publisher = self.input_str("  新出版社：", allow_empty=True)

            updated = self.manager.update_book(
                book_id,
                title=new_title if new_title else None,
                author=new_author if new_author else None,
                category=new_category if new_category else None,
                publisher=new_publisher if new_publisher else None,
            )
            print(f"\n✓ 修改成功！《{updated['title']}》信息已更新")
        except BookManagerError as e:
            print(f"\n✗ 修改失败：{e}")

    def action_delete(self):
        """删除图书"""
        print("\n【删除图书】")
        book_id = self.input_int("  请输入要删除的图书编号：")
        confirm = input("  确认删除？(y/N)：").strip().lower()
        if confirm != "y":
            print("  已取消删除")
            return

        try:
            deleted = self.manager.delete_book(book_id)
            print(f"\n✓ 已删除《{deleted['title']}》")
        except BookManagerError as e:
            print(f"\n✗ 删除失败：{e}")

    def action_search(self):
        """关键词检索"""
        print("\n【关键词检索】")
        keyword = self.input_str("  请输入关键词（匹配书名/作者）：")
        try:
            books = self.searcher.search_by_keyword(keyword)
            self.print_book_list(books)
        except BookManagerError as e:
            print(f"\n✗ 检索失败：{e}")

    def action_filter_category(self):
        """按分类筛选"""
        print("\n【按分类筛选】")
        category = self.input_str("  请输入分类名称：")
        try:
            books = self.searcher.filter_by_category(category)
            self.print_book_list(books)
        except BookManagerError as e:
            print(f"\n✗ 筛选失败：{e}")

    def action_filter_status(self):
        """按状态筛选"""
        print("\n【按借阅状态筛选】")
        print("  1. 可借阅")
        print("  2. 已借出")
        choice = self.input_int("  请选择：")
        try:
            if choice == 1:
                status = self.manager.STATUS_AVAILABLE
            elif choice == 2:
                status = self.manager.STATUS_BORROWED
            else:
                print("  无效选项")
                return
            books = self.searcher.filter_by_status(status)
            self.print_book_list(books)
        except BookManagerError as e:
            print(f"\n✗ 筛选失败：{e}")

    def action_toggle_status(self):
        """标记借出/归还"""
        print("\n【借阅状态管理】")
        book_id = self.input_int("  请输入图书编号：")
        print("  1. 标记为已借出")
        print("  2. 标记为已归还")
        choice = self.input_int("  请选择操作：")

        try:
            if choice == 1:
                book = self.manager.mark_borrowed(book_id)
                print(f"\n✓ 《{book['title']}》已标记为【已借出】")
            elif choice == 2:
                book = self.manager.mark_returned(book_id)
                print(f"\n✓ 《{book['title']}》已标记为【可借阅】")
            else:
                print("  无效选项")
        except BookManagerError as e:
            print(f"\n✗ 操作失败：{e}")

    def action_export(self):
        """导出清单"""
        print("\n【导出图书清单】")
        path = self.input_str(
            "  请输入导出路径（默认：export/books_list.txt）：",
            allow_empty=True
        ) or "export/books_list.txt"

        try:
            result = self.exporter.export_to_txt(path)
            print(f"\n✓ 导出成功！文件已保存至：{result}")
        except BookManagerError as e:
            print(f"\n✗ 导出失败：{e}")

    # ---------- 主循环 ----------

    def run(self):
        """启动CLI主循环"""
        self.print_header()
        while True:
            self.print_menu()
            choice = self.input_int("请输入选项编号：")

            if choice == 0:
                print("\n感谢使用，再见！\n")
                sys.exit(0)
            elif choice == 1:
                self.action_list_all()
            elif choice == 2:
                self.action_add()
            elif choice == 3:
                self.action_update()
            elif choice == 4:
                self.action_delete()
            elif choice == 5:
                self.action_search()
            elif choice == 6:
                self.action_filter_category()
            elif choice == 7:
                self.action_filter_status()
            elif choice == 8:
                self.action_toggle_status()
            elif choice == 9:
                self.action_export()
            else:
                print("\n  无效选项，请重新选择！")

            input("\n按回车键返回主菜单...")
