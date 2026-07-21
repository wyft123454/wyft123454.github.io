"""
检索筛选与导出模块
负责关键词模糊检索、分类/状态筛选，以及图书清单TXT导出功能
"""

import os
from datetime import datetime
from exceptions import InvalidInputError, ExportError


class BookSearcher:
    """图书检索筛选器"""

    def __init__(self, book_manager):
        """
        初始化检索器
        :param book_manager: BookManager实例
        """
        self.manager = book_manager

    def search_by_keyword(self, keyword):
        """
        关键词模糊检索（匹配书名或作者）
        :param keyword: 检索关键词
        :return: 匹配的图书列表
        """
        if not keyword or not str(keyword).strip():
            raise InvalidInputError("关键词", "不能为空")

        keyword = str(keyword).strip().lower()
        all_books = self.manager.get_all_books()
        result = []
        for book in all_books:
            if (keyword in book["title"].lower()
                    or keyword in book["author"].lower()):
                result.append(book)
        return result

    def filter_by_category(self, category):
        """
        按图书分类筛选
        :param category: 分类名称
        :return: 匹配的图书列表
        """
        if not category or not str(category).strip():
            raise InvalidInputError("分类", "不能为空")

        category = str(category).strip()
        all_books = self.manager.get_all_books()
        return [b for b in all_books if b["category"] == category]

    def filter_by_status(self, status):
        """
        按借阅状态筛选
        :param status: 借阅状态（可借阅/已借出）
        :return: 匹配的图书列表
        """
        if not status or not str(status).strip():
            raise InvalidInputError("借阅状态", "不能为空")

        status = str(status).strip()
        valid_status = [self.manager.STATUS_AVAILABLE,
                        self.manager.STATUS_BORROWED]
        if status not in valid_status:
            raise InvalidInputError(
                "借阅状态",
                f"必须为 '{self.manager.STATUS_AVAILABLE}' 或 '{self.manager.STATUS_BORROWED}'"
            )

        all_books = self.manager.get_all_books()
        return [b for b in all_books if b["status"] == status]


class BookExporter:
    """图书清单导出器"""

    def __init__(self, book_manager):
        """
        初始化导出器
        :param book_manager: BookManager实例
        """
        self.manager = book_manager

    def export_to_txt(self, output_path="export/books_list.txt",
                      books=None):
        """
        导出图书清单为TXT文本文件
        :param output_path: 输出文件路径
        :param books: 待导出的图书列表，不传则导出全部
        :return: 导出的文件路径
        """
        if books is None:
            books = self.manager.get_all_books()

        if not isinstance(books, list):
            raise ExportError("数据格式错误")

        # 确保输出目录存在
        output_dir = os.path.dirname(output_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir, exist_ok=True)

        try:
            with open(output_path, "w", encoding="utf-8") as f:
                # 写入标题
                f.write("=" * 60 + "\n")
                f.write("          个人藏书档案清单\n")
                f.write(f"          导出时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write("=" * 60 + "\n\n")

                if not books:
                    f.write("（暂无图书记录）\n")
                else:
                    f.write(f"共 {len(books)} 本图书\n\n")
                    f.write("-" * 60 + "\n")

                    for i, book in enumerate(books, 1):
                        f.write(f"【{i}】编号：{book['id']}\n")
                        f.write(f"    书名：{book['title']}\n")
                        f.write(f"    作者：{book['author']}\n")
                        f.write(f"    分类：{book['category']}\n")
                        if book.get("publisher"):
                            f.write(f"    出版社：{book['publisher']}\n")
                        f.write(f"    状态：{book['status']}\n")
                        f.write("-" * 60 + "\n")

                f.write("\n")
                f.write("=" * 60 + "\n")
                f.write("  本清单由 本地图书档案管理CLI工具 自动生成\n")
                f.write("=" * 60 + "\n")

            return output_path
        except IOError as e:
            raise ExportError(str(e))
