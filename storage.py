"""
本地JSON数据存储模块
负责图书数据的持久化读写，提供统一的数据访问接口
"""

import json
import os
from exceptions import StorageError


class JsonStorage:
    """JSON文件存储管理器"""

    def __init__(self, file_path="data/books.json"):
        """
        初始化存储管理器
        :param file_path: JSON数据文件路径
        """
        self.file_path = file_path
        self._ensure_data_dir()

    def _ensure_data_dir(self):
        """确保数据目录存在，不存在则创建"""
        data_dir = os.path.dirname(self.file_path)
        if data_dir and not os.path.exists(data_dir):
            os.makedirs(data_dir, exist_ok=True)

    def load_all(self):
        """
        读取全部图书数据
        :return: 图书列表（list[dict]），文件不存在则返回空列表
        """
        if not os.path.exists(self.file_path):
            return []
        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                if not isinstance(data, list):
                    return []
                return data
        except json.JSONDecodeError as e:
            raise StorageError("读取", f"数据文件格式损坏: {e}")
        except IOError as e:
            raise StorageError("读取", str(e))

    def save_all(self, books):
        """
        保存全部图书数据到文件
        :param books: 图书列表
        """
        if not isinstance(books, list):
            raise StorageError("保存", "数据格式错误，必须为列表")
        try:
            with open(self.file_path, "w", encoding="utf-8") as f:
                json.dump(books, f, ensure_ascii=False, indent=2)
        except IOError as e:
            raise StorageError("保存", str(e))

    def reset(self):
        """清空所有数据，重置为初始空状态"""
        self.save_all([])

    def get_next_id(self):
        """
        获取下一个可用的图书ID（自增）
        :return: 新ID（int）
        """
        books = self.load_all()
        if not books:
            return 1
        return max(book.get("id", 0) for book in books) + 1
