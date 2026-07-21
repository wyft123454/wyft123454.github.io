"""
全局异常处理模块
负责定义项目所有自定义异常，统一错误处理规范
"""


class BookManagerError(Exception):
    """项目基础异常类，所有自定义异常均继承此类"""
    pass


class BookNotFoundError(BookManagerError):
    """图书不存在异常"""

    def __init__(self, book_id=None):
        if book_id:
            super().__init__(f"编号为 {book_id} 的图书不存在")
        else:
            super().__init__("图书不存在")


class DuplicateBookError(BookManagerError):
    """图书重复异常（同书名+同作者）"""

    def __init__(self, title, author):
        super().__init__(f"图书《{title}》（作者：{author}）已存在，请勿重复添加")


class InvalidInputError(BookManagerError):
    """输入参数非法异常"""

    def __init__(self, field, reason="不能为空"):
        super().__init__(f"参数 [{field}] 无效：{reason}")


class StorageError(BookManagerError):
    """数据存储读写异常"""

    def __init__(self, operation, detail=""):
        super().__init__(f"数据{operation}失败：{detail}")


class ExportError(BookManagerError):
    """文件导出异常"""

    def __init__(self, detail=""):
        super().__init__(f"导出失败：{detail}")
