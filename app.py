"""
Web版后端 - Flask实现
复用现有book_manager核心模块，提供HTTP接口和页面渲染
"""

from flask import Flask, render_template, request, redirect, url_for, flash, send_file
from book_manager import BookManager
from search_export import BookSearcher, BookExporter
from exceptions import BookManagerError
import tempfile
import os

app = Flask(__name__)
app.secret_key = "book-manager-secret-key-2026"

# 初始化管理器
manager = BookManager()
searcher = BookSearcher(manager)
exporter = BookExporter(manager)


@app.route("/")
def index():
    """首页：图书列表 + 搜索筛选"""
    keyword = request.args.get("keyword", "").strip()
    category = request.args.get("category", "").strip()
    status = request.args.get("status", "").strip()

    books = manager.get_all_books()

    # 关键词检索
    if keyword:
        books = searcher.search_by_keyword(keyword)

    # 分类筛选
    if category:
        books = [b for b in books if b["category"] == category]

    # 状态筛选
    if status:
        books = [b for b in books if b["status"] == status]

    # 获取所有分类（用于下拉筛选）
    all_books = manager.get_all_books()
    categories = sorted(list(set(b["category"] for b in all_books)))

    total_count = len(all_books)
    available_count = len([b for b in all_books if b["status"] == "可借阅"])
    borrowed_count = len([b for b in all_books if b["status"] == "已借出"])

    return render_template(
        "index.html",
        books=books,
        keyword=keyword,
        category=category,
        status=status,
        categories=categories,
        total_count=total_count,
        available_count=available_count,
        borrowed_count=borrowed_count,
    )


@app.route("/book/add", methods=["GET", "POST"])
def add_book():
    """新增图书"""
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        author = request.form.get("author", "").strip()
        category = request.form.get("category", "未分类").strip() or "未分类"
        publisher = request.form.get("publisher", "").strip()

        try:
            manager.add_book(title, author, category, publisher)
            flash("✓ 图书添加成功！", "success")
            return redirect(url_for("index"))
        except BookManagerError as e:
            flash(f"✗ 添加失败：{e}", "error")

    return render_template("edit.html", book=None, mode="add")


@app.route("/book/edit/<int:book_id>", methods=["GET", "POST"])
def edit_book(book_id):
    """编辑图书"""
    try:
        book = manager.get_book_by_id(book_id)
    except BookManagerError as e:
        flash(f"✗ {e}", "error")
        return redirect(url_for("index"))

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        author = request.form.get("author", "").strip()
        category = request.form.get("category", "").strip()
        publisher = request.form.get("publisher", "").strip()

        try:
            manager.update_book(
                book_id,
                title=title if title else None,
                author=author if author else None,
                category=category if category else None,
                publisher=publisher,
            )
            flash("✓ 修改成功！", "success")
            return redirect(url_for("index"))
        except BookManagerError as e:
            flash(f"✗ 修改失败：{e}", "error")

    return render_template("edit.html", book=book, mode="edit")


@app.route("/book/delete/<int:book_id>", methods=["POST"])
def delete_book(book_id):
    """删除图书"""
    try:
        manager.delete_book(book_id)
        flash("✓ 删除成功！", "success")
    except BookManagerError as e:
        flash(f"✗ 删除失败：{e}", "error")
    return redirect(url_for("index"))


@app.route("/book/status/<int:book_id>/<action>")
def toggle_status(book_id, action):
    """切换借阅状态"""
    try:
        if action == "borrow":
            book = manager.mark_borrowed(book_id)
            flash(f"✓ 《{book['title']}》已标记为已借出", "success")
        elif action == "return":
            book = manager.mark_returned(book_id)
            flash(f"✓ 《{book['title']}》已归还，状态恢复可借阅", "success")
        else:
            flash("✗ 无效操作", "error")
    except BookManagerError as e:
        flash(f"✗ 操作失败：{e}", "error")
    return redirect(url_for("index"))


@app.route("/export")
def export_books():
    """导出图书清单"""
    # 生成临时文件
    temp_dir = tempfile.gettempdir()
    output_path = os.path.join(temp_dir, "books_list.txt")

    try:
        exporter.export_to_txt(output_path)
        return send_file(output_path, as_attachment=True,
                         download_name="图书档案清单.txt")
    except BookManagerError as e:
        flash(f"✗ 导出失败：{e}", "error")
        return redirect(url_for("index"))


if __name__ == "__main__":
    print("\n" + "=" * 50)
    print("  本地图书档案管理系统 - Web版")
    print("  访问地址：http://localhost:5000")
    print("=" * 50 + "\n")
    app.run(debug=True, host="0.0.0.0", port=5000)
