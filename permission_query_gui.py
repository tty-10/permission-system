# -*- coding: utf-8 -*-
"""
权限系统桌面查询工具
=====================
直接读取本目录下的 permission_system.db (SQLite)，无需启动后端服务。
只读模式：仅允许 SELECT / PRAGMA / EXPLAIN / WITH 语句，防止误改数据。

用法：
    python permission_query_gui.py [数据库路径]
    数据库路径缺省时自动使用脚本同目录下的 permission_system.db

功能：
    - 下拉选择数据表，一键加载
    - SQL 输入框自由查询
    - 快捷查询按钮（用户+角色、角色+权限、用户权限汇总等）
    - 结果区支持点击列头排序、关键字过滤、导出 CSV
"""
import csv
import os
import sqlite3
import sys
import time
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

# ---- Windows 高分屏 DPI 适配（字体更清晰） ----
if sys.platform == "win32":
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(BASE_DIR, "permission_system.db")

# 只读语句白名单（首关键字小写）
READONLY_KEYWORDS = {"select", "pragma", "explain", "with"}

# 快捷查询模板
QUICK_QUERIES = {
    "用户+角色": (
        "SELECT u.id, u.username, u.real_name, u.phone, u.is_active, u.is_superuser,\n"
        "       GROUP_CONCAT(r.name) AS roles\n"
        "FROM users u\n"
        "LEFT JOIN user_roles ur ON ur.user_id = u.id\n"
        "LEFT JOIN roles r   ON r.id = ur.role_id\n"
        "GROUP BY u.id;"
    ),
    "角色+权限": (
        "SELECT r.id, r.name, r.code, r.is_active,\n"
        "       GROUP_CONCAT(p.code) AS permissions\n"
        "FROM roles r\n"
        "LEFT JOIN role_permissions rp ON rp.role_id = r.id\n"
        "LEFT JOIN permissions p       ON p.id = rp.permission_id\n"
        "GROUP BY r.id;"
    ),
    "用户权限汇总": (
        "SELECT u.username, u.is_superuser,\n"
        "       GROUP_CONCAT(DISTINCT p.code) AS permissions\n"
        "FROM users u\n"
        "LEFT JOIN user_roles ur       ON ur.user_id = u.id\n"
        "LEFT JOIN role_permissions rp ON rp.role_id = ur.role_id\n"
        "LEFT JOIN permissions p       ON p.id = rp.permission_id\n"
        "GROUP BY u.id;"
    ),
    "用户组织": (
        "SELECT u.username, u.real_name,\n"
        "       GROUP_CONCAT(o.name) AS organizations\n"
        "FROM users u\n"
        "LEFT JOIN user_organizations uo ON uo.user_id = u.id\n"
        "LEFT JOIN organizations o       ON o.id = uo.organization_id\n"
        "GROUP BY u.id;"
    ),
    "最近登录日志": (
        "SELECT id, username, action, detail, ip_address, status, created_at\n"
        "FROM audit_logs ORDER BY id DESC LIMIT 50;"
    ),
    "待审批申请": (
        "SELECT * FROM dept_change_requests WHERE status = 'pending' ORDER BY id DESC;"
    ),
}


def display_len(value) -> int:
    """估算文本显示宽度：中文字符按 13px，ASCII 按 7px。"""
    s = str(value) if value is not None else ""
    return sum(13 if ord(ch) > 127 else 7 for ch in s)


def _safe_key(value):
    """排序用的键：None 转空串。"""
    return "" if value is None else value


class QueryApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.conn = None  # 连接按查询临时建立，不长期持有
        self._cols: list[str] = []
        self._rows: list[list] = []
        self._sort_col = None
        self._sort_asc = True

        root.title(f"权限系统查询工具 — {os.path.basename(DB_PATH)}")
        root.geometry("980x640")
        root.minsize(760, 480)

        # 字体（中文友好）
        style = ttk.Style()
        default_font = ("Microsoft YaHei UI", 10)
        root.option_add("*Font", default_font)
        style.configure("Treeview", font=("Microsoft YaHei UI", 9), rowheight=24)
        style.configure("Treeview.Heading", font=("Microsoft YaHei UI", 9, "bold"))

        self._build_toolbar()
        self._build_quick_bar()
        self._build_sql_box()
        self._build_results()
        self._build_statusbar()

        self._load_table_list()

    # ---------------------------------------------------------------- 界面
    def _build_toolbar(self):
        bar = ttk.Frame(self.root)
        bar.pack(side="top", fill="x", padx=8, pady=(8, 4))

        ttk.Label(bar, text="数据表:").pack(side="left")
        self.table_var = tk.StringVar()
        self.table_combo = ttk.Combobox(bar, textvariable=self.table_var, width=22, state="readonly")
        self.table_combo.pack(side="left", padx=(4, 6))
        self.table_combo.bind("<<ComboboxSelected>>", lambda e: self.load_table())

        ttk.Button(bar, text="加载表", command=self.load_table).pack(side="left")

        ttk.Label(bar, text="行数上限:").pack(side="left", padx=(16, 4))
        self.limit_var = tk.StringVar(value="200")
        ttk.Spinbox(bar, from_=10, to=5000, textvariable=self.limit_var, width=7).pack(side="left")

        ttk.Button(bar, text="导出 CSV", command=self.export_csv).pack(side="left", padx=(16, 0))

        ttk.Label(bar, text="筛选:").pack(side="right", padx=(8, 0))
        self.filter_var = tk.StringVar()
        self.filter_entry = ttk.Entry(bar, textvariable=self.filter_var, width=16)
        self.filter_entry.pack(side="right")
        self.filter_var.trace_add("write", lambda *a: self._apply_filter())

    def _build_quick_bar(self):
        bar = ttk.Frame(self.root)
        bar.pack(side="top", fill="x", padx=8, pady=2)
        ttk.Label(bar, text="快捷查询:").pack(side="left")
        for name, sql in QUICK_QUERIES.items():
            ttk.Button(bar, text=name, command=lambda s=sql: self.run_sql(s)).pack(side="left", padx=2)

    def _build_sql_box(self):
        frame = ttk.LabelFrame(self.root, text="SQL 查询（只读）")
        frame.pack(side="top", fill="x", padx=8, pady=4)

        text_frame = ttk.Frame(frame)
        text_frame.pack(fill="x", padx=6, pady=6)
        self.sql_text = tk.Text(text_frame, height=4, font=("Consolas", 10), wrap="word",
                                undo=True, relief="solid", borderwidth=1)
        scroll = ttk.Scrollbar(text_frame, command=self.sql_text.yview)
        self.sql_text.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.sql_text.pack(side="left", fill="both", expand=True)

        # Ctrl+Enter 执行
        self.sql_text.bind("<Control-Return>", lambda e: self.run_sql(self.sql_text.get("1.0", "end")))

        btn_bar = ttk.Frame(frame)
        btn_bar.pack(fill="x", padx=6, pady=(0, 6))
        ttk.Button(btn_bar, text="执行 (Ctrl+Enter)", command=lambda: self.run_sql(self.sql_text.get("1.0", "end"))).pack(side="left")
        ttk.Button(btn_bar, text="清空", command=lambda: self.sql_text.delete("1.0", "end")).pack(side="left", padx=6)

    def _build_results(self):
        frame = ttk.Frame(self.root)
        frame.pack(side="top", fill="both", expand=True, padx=8, pady=4)

        self.tree = ttk.Treeview(frame, show="headings", selectmode="browse")
        vsb = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        frame.rowconfigure(0, weight=1)
        frame.columnconfigure(0, weight=1)

    def _build_statusbar(self):
        self.status_var = tk.StringVar(value="就绪。选择左侧数据表或输入 SQL 查询。")
        bar = ttk.Label(self.root, textvariable=self.status_var, anchor="w", relief="sunken", padding=(6, 2))
        bar.pack(side="bottom", fill="x")

    # ---------------------------------------------------------------- 数据
    def _connect(self) -> sqlite3.Connection:
        if not os.path.exists(DB_PATH):
            raise sqlite3.Error(f"数据库文件不存在: {DB_PATH}\n请先运行 seed.py 生成数据。")
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        return conn

    def _load_table_list(self):
        try:
            conn = self._connect()
            try:
                tables = [
                    r["name"] for r in conn.execute(
                        "SELECT name FROM sqlite_master WHERE type='table' "
                        "AND name NOT LIKE 'sqlite_%' ORDER BY name"
                    )
                ]
            finally:
                conn.close()
        except sqlite3.Error as e:
            messagebox.showerror("无法连接数据库", str(e))
            self.status_var.set(f"错误: {e}")
            return

        if not tables:
            self.status_var.set("数据库中没有业务表，请先运行 seed.py。")
            return
        self.table_combo["values"] = tables
        self.table_combo.current(0)

    def load_table(self):
        table = self.table_var.get().strip()
        if not table:
            return
        limit = self._get_limit()
        sql = f'SELECT * FROM "{table}" LIMIT {limit}'
        # 同时展示该表的字段信息
        self.run_sql(sql, extra_sql=f"PRAGMA table_info(\"{table}\")")

    def _get_limit(self) -> int:
        try:
            return max(10, int(self.limit_var.get()))
        except ValueError:
            return 200

    def run_sql(self, sql: str, extra_sql: str = ""):
        """执行只读 SQL 并展示结果。extra_sql 用于加载表格时附带字段信息。"""
        sql = sql.strip().rstrip(";").strip()
        if not sql:
            return
        first = sql.split(None, 1)[0].lower() if sql else ""
        if first not in READONLY_KEYWORDS:
            messagebox.showwarning("已拦截", "查询工具为只读，仅支持 SELECT / PRAGMA / EXPLAIN / WITH 语句。")
            return

        t0 = time.time()
        try:
            conn = self._connect()
            try:
                cur = conn.execute(sql)
                rows = cur.fetchall()
                if cur.description:
                    cols = [d[0] for d in cur.description]
                else:
                    cols = []
                    rows = []
                col_info = ""
                if extra_sql:
                    try:
                        meta = conn.execute(extra_sql).fetchall()
                        if meta:
                            col_info = "  字段: " + ", ".join(f"{m['name']}({m['type']})" for m in meta)
                    except sqlite3.Error:
                        pass
            finally:
                conn.close()
        except sqlite3.Error as e:
            messagebox.showerror("查询失败", str(e))
            self.status_var.set(f"查询失败: {e}")
            return

        self._cols, self._rows = self._unique_cols(cols), [list(r) for r in rows]
        self._sort_col, self._sort_asc = None, True
        self._render()
        elapsed = time.time() - t0
        self.status_var.set(
            f"查询成功 · {len(self._rows)} 行 · 耗时 {elapsed*1000:.0f} ms{col_info}"
        )

    @staticmethod
    def _unique_cols(cols: list[str]) -> list[str]:
        """列名去重，避免 Treeview 列标识冲突。"""
        seen = {}
        result = []
        for c in cols:
            name = c or "col"
            if name in seen:
                seen[name] += 1
                name = f"{name}_{seen[name]}"
            else:
                seen[name] = 0
            result.append(name)
        return result

    # ---------------------------------------------------------------- 渲染
    def _render(self):
        self.tree.delete(*self.tree.get_children())
        self.tree["columns"] = self._cols
        for c in self._cols:
            self.tree.heading(c, text=c, command=lambda col=c: self._toggle_sort(col))
            self.tree.column(c, width=120, minwidth=40, anchor="w", stretch=True)

        # 计算列宽：采样表头 + 前 100 行
        samples = [self._cols] + self._rows[:100]
        widths = {}
        for c in self._cols:
            idx = self._cols.index(c)
            max_len = max(display_len(row[idx]) for row in samples) if samples else 40
            widths[c] = min(max(60, max_len + 18), 420)

        shown = self._apply_filter(inplace=False)
        for row in shown:
            self.tree.insert("", "end", values=[str(v) if v is not None else "" for v in row])

        for c, w in widths.items():
            self.tree.column(c, width=w)

    def _current_rows(self):
        """返回按当前排序后的完整行。"""
        if not self._sort_col or self._sort_col not in self._cols:
            return self._rows
        idx = self._cols.index(self._sort_col)
        # 数值感知排序
        values = [row[idx] for row in self._rows]
        numeric = all(isinstance(v, (int, float)) for v in values)
        if numeric:
            key = lambda r: r[idx]
        else:
            key = lambda r: str(_safe_key(r[idx]))
        return sorted(self._rows, key=key, reverse=not self._sort_asc)

    def _apply_filter(self, inplace: bool = True):
        kw = self.filter_var.get().strip().lower()
        rows = self._current_rows()
        if kw:
            rows = [
                row for row in rows
                if any(kw in str(_safe_key(v)).lower() for v in row)
            ]
        if inplace:
            self.tree.delete(*self.tree.get_children())
            for row in rows:
                self.tree.insert("", "end", values=[str(v) if v is not None else "" for v in row])
            self.status_var.set(f"筛选后 {len(rows)} / {len(self._rows)} 行")
        return rows

    def _toggle_sort(self, col: str):
        if self._sort_col == col:
            self._sort_asc = not self._sort_asc
        else:
            self._sort_col, self._sort_asc = col, True
        self._apply_filter(inplace=True)

    # ---------------------------------------------------------------- 导出
    def export_csv(self):
        if not self._cols:
            messagebox.showinfo("提示", "当前没有可导出的结果。")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".csv", filetypes=[("CSV 文件", "*.csv")],
            initialfile="query_result.csv",
        )
        if not path:
            return
        try:
            with open(path, "w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f)
                writer.writerow(self._cols)
                writer.writerows(self._rows)
        except OSError as e:
            messagebox.showerror("导出失败", str(e))
            return
        self.status_var.set(f"已导出 {len(self._rows)} 行 → {path}")


def main():
    root = tk.Tk()
    try:
        QueryApp(root)
    except sqlite3.Error as e:
        messagebox.showerror("无法连接数据库", str(e))
        sys.exit(1)
    root.mainloop()


if __name__ == "__main__":
    main()
