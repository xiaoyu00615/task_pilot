### 第一步：先明确最终的项目文件结构（确保路径正确）
```
TaskPilot /  # 项目根目录
├─ main_pyqt.py  # 程序入口（启动文件）
├─ ui_pyqt /
│  ├─ widgets /
│  │  ├─ task_item_ui.py  # 单个任务项UI（纯UI，抛信号）
│  │  └─ TaskList.py  # 列表容器UI（管理多个task_item_ui）
│  ├─ logic /
│  │  ├─ task_form_logic.py  # 逻辑层（串联UI和业务层）
│  │  └─ task_list_manager.py  # 任务业务层（核心逻辑）
│  └─ utils /
│     └─ task_persistence.py  # 持久化工具（JSON读写）
└─ data /  # 自动生成，存放tasks.json
```

### 第二步：逐个编写完整文件内容（可直接复制运行）

#### 1. 持久化工具：`ui_pyqt/utils/task_persistence.py`
```python
import json
import os
from datetime import datetime


class TaskPersistence:
    """纯IO工具：只负责任务数据的JSON读写，不处理业务逻辑"""

    def __init__(self, json_file_path=None):
        if json_file_path is None:
            # 自动定位项目根目录下的data/tasks.json
            BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            DATA_DIR = os.path.join(BASE_DIR, "data")
            self.json_file = os.path.join(DATA_DIR, "tasks.json")
        else:
            self.json_file = json_file_path

    def _ensure_dir_exists(self):
        """确保存储文件夹存在"""
        dir_path = os.path.dirname(self.json_file)
        if not os.path.exists(dir_path):
            os.makedirs(dir_path)

    def save_tasks(self, tasks):
        """保存任务到JSON"""
        self._ensure_dir_exists()
        try:
            with open(self.json_file, "w", encoding="utf-8") as f:
                json.dump(tasks, f, ensure_ascii=False, indent=4)
            print(f"✅ 任务已保存到：{self.json_file}")
            return True
        except Exception as e:
            print(f"❌ 保存失败：{e}")
            return False

    def load_tasks(self):
        """从JSON加载任务"""
        if not os.path.exists(self.json_file):
            print(f"ℹ️ 未找到任务文件：{self.json_file}")
            return []
        try:
            with open(self.json_file, "r", encoding="utf-8") as f:
                tasks = json.load(f)
            print(f"✅ 加载 {len(tasks)} 个任务")
            return tasks
        except json.JSONDecodeError:
            print("❌ JSON格式错误，返回空列表")
            return []
        except Exception as e:
            print(f"❌ 加载失败：{e}")
            return []

    def backup_tasks(self):
        """备份任务文件（可选）"""
        if not os.path.exists(self.json_file):
            return False
        backup_file = f"{self.json_file}.bak_{datetime.now().strftime('%Y%m%d%H%M%S')}"
        try:
            import shutil
            shutil.copy(self.json_file, backup_file)
            print(f"✅ 备份到：{backup_file}")
            return True
        except Exception as e:
            print(f"❌ 备份失败：{e}")
            return False


```

#### 2. 任务业务层：`ui_pyqt/logic/task_list_manager.py`
```python
from datetime import datetime
from ui_pyqt.utils.task_persistence import TaskPersistence


class TaskListManager:
    """纯业务逻辑：只处理任务增删改查、状态判断，不碰UI"""

    def __init__(self, persistence: TaskPersistence = None):
        self.all_tasks = []
        # 注入持久化工具（解耦）
        self.persistence = persistence or TaskPersistence()
        # 启动时自动加载任务
        self._load_tasks()

    # ========== 核心业务方法 ==========
    def add_task(self, task_name, deadline, important, urgency, label, category):
        """添加新任务（接收表单数据，返回新任务）"""
        task = {
            "id": len(self.all_tasks) + 1,
            "name": task_name,
            "deadline": deadline,  # 格式：%Y-%m-%d %H:%M:%S
            "important": important,
            "urgency": urgency,
            "label": label,
            "category": category,
            "status": "unfinished",
            "create_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        self._update_task_status(task)
        self.all_tasks.append(task)
        # 保存到JSON
        self.persistence.backup_tasks()
        self.persistence.save_tasks(self.all_tasks)
        # 修复ID（保证连续）
        self._fix_task_ids()
        return task

    def _update_task_status(self, task):
        """更新任务状态（判断是否超时）"""
        if task["status"] == "completed":
            return
        try:
            deadline_dt = datetime.strptime(task["deadline"], "%Y-%m-%d %H:%M:%S")
            task["status"] = "overdue" if datetime.now() > deadline_dt else "unfinished"
        except Exception as e:
            print(f"⚠️ 解析截止时间失败：{e}")
            task["status"] = "unfinished"

    def get_tasks_by_status(self, status):
        """按状态筛选任务（unfinished/overdue/completed）"""
        for task in self.all_tasks:
            self._update_task_status(task)
        return [task for task in self.all_tasks if task["status"] == status]

    def complete_task(self, task_id):
        """标记任务为已完成"""
        for task in self.all_tasks:
            if task["id"] == task_id:
                task["status"] = "completed"
                self.persistence.save_tasks(self.all_tasks)
                self._fix_task_ids()
                return True
        return False

    def delete_task(self, task_id):
        """删除指定ID的任务"""
        for idx, task in enumerate(self.all_tasks):
            if task["id"] == task_id:
                del self.all_tasks[idx]
                self.persistence.save_tasks(self.all_tasks)
                self._fix_task_ids()
                return True
        return False

    def clear_all_tasks(self):
        """清空所有任务"""
        self.all_tasks.clear()
        self.persistence.save_tasks(self.all_tasks)

    def format_task_for_ui(self, task):
        """格式化任务文本（供基础UI使用）"""
        return (
            f"【{task['name']}】\n"
            f"截止：{task['deadline']} | 重要：{task['important']} | 紧急：{task['urgency']}"
        )

    # ========== 辅助方法 ==========
    def _load_tasks(self):
        """加载任务（调用持久化工具）"""
        self.all_tasks = self.persistence.load_tasks()
        self._fix_task_ids()

    def _fix_task_ids(self):
        """修复任务ID（保证连续唯一）"""
        for idx, task in enumerate(self.all_tasks):
            task["id"] = idx + 1


```

#### 3. 单个任务项UI：`ui_pyqt/widgets/task_item_ui.py`
```python
from PyQt5.QtWidgets import (QWidget, QHBoxLayout, QLabel, QPushButton,
                             QVBoxLayout, QSizePolicy)
from PyQt5.QtGui import Qt
from PyQt5.QtCore import pyqtSignal, QSize


class TaskItemUI(QWidget):
    """纯UI类：单个任务项的所有UI渲染，仅抛信号不处理逻辑"""
    # 自定义信号（携带任务ID）
    complete_clicked = pyqtSignal(int)
    delete_clicked = pyqtSignal(int)

    def __init__(self, task_data: dict, parent=None):
        super().__init__(parent)
        self.task_data = task_data
        self.task_id = task_data.get("id", 0)
        self._init_ui()
        self._update_ui_by_status()

    def _init_ui(self):
        """初始化任务项UI布局和样式"""
        # 整体垂直布局
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(8, 6, 8, 6)
        main_layout.setSpacing(4)

        # 1. 状态+任务名行
        info_layout = QHBoxLayout()
        # 状态标签
        self.status_label = QLabel()
        self.status_label.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.status_label.setStyleSheet("padding: 2px 8px; border-radius: 4px; font-size: 12px;")
        info_layout.addWidget(self.status_label)
        # 任务名
        self.name_label = QLabel(f"任务：{self.task_data.get('name', '未命名')}")
        self.name_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.name_label.setStyleSheet("font-size: 14px; font-weight: 500;")
        info_layout.addWidget(self.name_label)
        main_layout.addLayout(info_layout)

        # 2. 详情行（截止时间+优先级）
        detail_layout = QHBoxLayout()
        self.deadline_label = QLabel(f"截止：{self.task_data.get('deadline', '无')}")
        self.deadline_label.setStyleSheet("font-size: 12px; color: #666;")
        detail_layout.addWidget(self.deadline_label)

        priority = f"重要：{self.task_data.get('important', '中')} | 紧急：{self.task_data.get('urgency', '中')}"
        self.priority_label = QLabel(priority)
        self.priority_label.setStyleSheet("font-size: 12px; color: #666;")
        detail_layout.addWidget(self.priority_label)
        main_layout.addLayout(detail_layout)

        # 3. 操作按钮行
        btn_layout = QHBoxLayout()
        # 完成按钮
        self.complete_btn = QPushButton("完成")
        self.complete_btn.setStyleSheet("""
            QPushButton {padding: 4px 12px; border-radius: 4px; border: none; background: #28a745; color: white;}
            QPushButton:hover {background: #218838;}
            QPushButton:disabled {background: #6c757d;}
        """)
        self.complete_btn.clicked.connect(self._on_complete_click)
        btn_layout.addWidget(self.complete_btn)
        # 删除按钮
        self.delete_btn = QPushButton("删除")
        self.delete_btn.setStyleSheet("""
            QPushButton {padding: 4px 12px; border-radius: 4px; border: none; background: #dc3545; color: white;}
            QPushButton:hover {background: #c82333;}
        """)
        self.delete_btn.clicked.connect(self._on_delete_click)
        btn_layout.addWidget(self.delete_btn)
        main_layout.addLayout(btn_layout)

        # 整体样式
        self.setStyleSheet("""
            QWidget {background: white; border: 1px solid #eee; border-radius: 6px;}
            QWidget:hover {border-color: #ccc; background: #f8f9fa;}
        """)

    def _update_ui_by_status(self):
        """根据任务状态更新样式"""
        status = self.task_data.get("status", "unfinished")
        if status == "overdue":
            self.status_label.setText("超时")
            self.status_label.setStyleSheet(self.status_label.styleSheet() + "background: #dc3545; color: white;")
            self.deadline_label.setStyleSheet("font-size: 12px; color: #dc3545; font-weight: 500;")
        elif status == "unfinished":
            self.status_label.setText("未完成")
            self.status_label.setStyleSheet(self.status_label.styleSheet() + "background: #007bff; color: white;")
        elif status == "completed":
            self.status_label.setText("已完成")
            self.status_label.setStyleSheet(self.status_label.styleSheet() + "background: #28a745; color: white;")
            self.complete_btn.setEnabled(False)
            self.name_label.setStyleSheet(self.name_label.styleSheet() + "text-decoration: line-through; color: #666;")

    def refresh_ui(self, new_task_data: dict):
        """刷新任务项UI（外部更新数据后调用）"""
        self.task_data = new_task_data
        self.task_id = new_task_data.get("id", 0)
        self._update_ui_by_status()
        self.name_label.setText(f"任务：{new_task_data.get('name', '未命名')}")
        self.deadline_label.setText(f"截止：{new_task_data.get('deadline', '无')}")

    # ========== 信号触发 ==========
    def _on_complete_click(self):
        """点击完成：只抛信号"""
        self.complete_clicked.emit(self.task_id)

    def _on_delete_click(self):
        """点击删除：只抛信号"""
        self.delete_clicked.emit(self.task_id)

    # 适配列表项大小
    def sizeHint(self):
        return QSize(200, 100)


```

#### 4. 列表容器UI：`ui_pyqt/widgets/TaskList.py`
```python
from PyQt5.QtWidgets import QWidget, QGroupBox, QListWidget, QVBoxLayout, QListWidgetItem
from PyQt5.QtCore import pyqtSignal
# 导入单个任务项UI
from .task_item_ui import TaskItemUI


class CreateTaskList(QWidget):
    """列表容器：管理多个TaskItemUI，转发信号到逻辑层"""
    # 转发信号（和TaskItemUI一致）
    task_complete = pyqtSignal(int)
    task_delete = pyqtSignal(int)

    def __init__(self, title: str, parent=None):
        super().__init__(parent)
        self.title = title
        self._init_container_ui()

    def _init_container_ui(self):
        """初始化列表容器（分组框+列表控件）"""
        # 分组框（带标题）
        self.group_box = QGroupBox(self.title)
        self.group_box.setStyleSheet("""
            QGroupBox {
                border: 1px solid #ddd;
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                top: 5px;
                font-size: 14px;
                font-weight: 500;
            }
        """)

        # 列表控件（承载TaskItemUI）
        self.list_widget = QListWidget()
        self.list_widget.setStyleSheet("""
            QListWidget {border: none; background: #fafafa;}
            QListWidget::item {padding: 4px;}
        """)
        self.list_widget.setMinimumHeight(300)
        self.list_widget.setMinimumWidth(250)

        # 布局整合
        group_layout = QVBoxLayout(self.group_box)
        group_layout.addWidget(self.list_widget)
        group_layout.setContentsMargins(10, 10, 10, 10)

        main_layout = QVBoxLayout(self)
        main_layout.addWidget(self.group_box)
        main_layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(main_layout)

    # ========== 任务项管理 ==========
    def add_task_item(self, task_data: dict):
        """添加单个TaskItemUI到列表"""
        list_item = QListWidgetItem()
        task_item_ui = TaskItemUI(task_data, self)
        # 绑定信号：TaskItemUI → 容器转发
        task_item_ui.complete_clicked.connect(self.task_complete.emit)
        task_item_ui.delete_clicked.connect(self.task_delete.emit)
        # 设置大小
        list_item.setSizeHint(task_item_ui.sizeHint())
        # 添加到列表
        self.list_widget.addItem(list_item)
        self.list_widget.setItemWidget(list_item, task_item_ui)

    def add_task_items(self, task_data_list: list):
        """批量添加任务项"""
        self.clear_all_items()
        for task_data in task_data_list:
            self.add_task_item(task_data)

    def clear_all_items(self):
        """清空所有任务项"""
        self.list_widget.clear()

    def refresh_task_items(self, task_data_list: list):
        """刷新列表（清空后重新添加）"""
        self.add_task_items(task_data_list)


```

#### 5. 逻辑层（串联UI和业务）：`ui_pyqt/logic/task_form_logic.py`
```python
from PyQt5.QtWidgets import QMessageBox
from ui_pyqt.logic.task_list_manager import TaskListManager


class TaskFormLogic:
    """逻辑层：绑定UI信号 → 调用业务层 → 刷新UI"""

    def __init__(self, ui):
        self.ui = ui
        self.task_manager = TaskListManager()  # 实例化业务层
        self._bind_all_signals()  # 绑定所有UI信号
        self._refresh_all_lists()  # 初始化刷新列表

    def _bind_all_signals(self):
        """绑定所有UI交互信号"""
        # 1. 表单提交按钮（需UI层有task_submit按钮）
        if hasattr(self.ui, "task_submit"):
            self.ui.task_submit.clicked.connect(self.on_task_submit)
        # 2. 任务列表的完成/删除信号
        self._bind_list_signals()

    def _bind_list_signals(self):
        """绑定列表容器的转发信号"""
        # 未完成列表
        self.ui.unfinished_list.task_complete.connect(self.on_task_complete)
        self.ui.unfinished_list.task_delete.connect(self.on_task_delete)
        # 超时列表
        self.ui.overdue_list.task_complete.connect(self.on_task_complete)
        self.ui.overdue_list.task_delete.connect(self.on_task_delete)
        # 已完成列表
        self.ui.completed_list.task_delete.connect(self.on_task_delete)

    # ========== 业务逻辑处理 ==========
    def on_task_submit(self):
        """处理表单提交（添加新任务）"""
        # 1. 获取表单数据（需UI层实现get_form_data方法）
        try:
            form_data = self.ui.get_form_data()
        except Exception as e:
            QMessageBox.warning(self.ui, "错误", f"获取表单数据失败：{e}")
            return
        # 校验任务名
        if not form_data.get("task_name"):
            QMessageBox.warning(self.ui, "错误", "任务名称不能为空！")
            return
        # 2. 调用业务层添加任务
        self.task_manager.add_task(
            task_name=form_data["task_name"],
            deadline=form_data["deadline_datetime"],
            important=form_data["task_important"],
            urgency=form_data["task_urgency"],
            label=form_data.get("task_label", ""),
            category=form_data.get("task_category", "")
        )
        # 3. 刷新UI+清空表单
        self._refresh_all_lists()
        if hasattr(self.ui, "clear_form_data"):
            self.ui.clear_form_data()
        QMessageBox.information(self.ui, "成功", "任务添加成功！")

    def on_task_complete(self, task_id: int):
        """处理任务完成事件"""
        if self.task_manager.complete_task(task_id):
            self._refresh_all_lists()
            QMessageBox.information(self.ui, "成功", f"任务ID{task_id}已标记为完成！")
        else:
            QMessageBox.warning(self.ui, "错误", f"未找到任务ID{task_id}")

    def on_task_delete(self, task_id: int):
        """处理任务删除事件"""
        confirm = QMessageBox.question(self.ui, "确认", f"是否删除任务ID{task_id}？")
        if confirm == QMessageBox.Yes:
            if self.task_manager.delete_task(task_id):
                self._refresh_all_lists()
                QMessageBox.information(self.ui, "成功", f"任务ID{task_id}已删除！")
            else:
                QMessageBox.warning(self.ui, "错误", f"未找到任务ID{task_id}")

    # ========== 刷新UI ==========
    def _refresh_all_lists(self):
        """从业务层获取数据，刷新所有列表UI"""
        # 1. 从业务层获取各状态任务
        unfinished_tasks = self.task_manager.get_tasks_by_status("unfinished")
        overdue_tasks = self.task_manager.get_tasks_by_status("overdue")
        completed_tasks = self.task_manager.get_tasks_by_status("completed")
        # 2. 刷新UI列表
        self.ui.unfinished_list.refresh_task_items(unfinished_tasks)
        self.ui.overdue_list.refresh_task_items(overdue_tasks)
        self.ui.completed_list.refresh_task_items(completed_tasks)


```

#### 6. 程序入口：`main_pyqt.py`
```python
import sys
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QHBoxLayout,
                             QFormLayout, QLineEdit, QDateTimeEdit, QComboBox,
                             QPushButton, QVBoxLayout)
from PyQt5.QtCore import QDateTime
# 导入自定义组件
from ui_pyqt.widgets.TaskList import CreateTaskList
from ui_pyqt.logic.task_form_logic import TaskFormLogic


class TaskFormUI(QMainWindow):
    """主界面UI：整合表单和列表"""

    def __init__(self):
        super().__init__()
        self._init_ui()

    def _init_ui(self):
        self.setWindowTitle("任务管理系统")
        self.resize(1200, 700)

        # 中心窗口
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(10, 10, 10, 10)

        # ========== 左侧表单 ==========
        form_widget = QWidget()
        form_widget.setFixedWidth(350)
        self.form_layout = QFormLayout(form_widget)
        self.form_layout.setSpacing(10)
        self.form_layout.setContentsMargins(10, 10, 10, 10)

        # 表单控件
        self.task_name_edit = QLineEdit()
        self.deadline_edit = QDateTimeEdit(QDateTime.currentDateTime().addDays(1))
        self.deadline_edit.setDisplayFormat("yyyy-MM-dd HH:mm:ss")
        self.important_combo = QComboBox()
        self.important_combo.addItems(["低", "中", "高"])
        self.urgency_combo = QComboBox()
        self.urgency_combo.addItems(["低", "中", "高"])
        self.label_edit = QLineEdit(placeholderText="标签（可选）")
        self.category_combo = QComboBox()
        self.category_combo.addItems(["工作", "生活", "学习"])
        self.task_submit = QPushButton("添加任务")

        # 添加到表单布局
        self.form_layout.addRow("任务名称：", self.task_name_edit)
        self.form_layout.addRow("截止时间：", self.deadline_edit)
        self.form_layout.addRow("重要程度：", self.important_combo)
        self.form_layout.addRow("紧急程度：", self.urgency_combo)
        self.form_layout.addRow("标签：", self.label_edit)
        self.form_layout.addRow("分类：", self.category_combo)
        self.form_layout.addRow("", self.task_submit)

        # ========== 右侧列表 ==========
        list_widget = QWidget()
        list_layout = QHBoxLayout(list_widget)
        list_layout.setSpacing(10)
        list_layout.setContentsMargins(10, 10, 10, 10)

        # 创建三个列表容器
        self.unfinished_list = CreateTaskList("未完成任务")
        self.overdue_list = CreateTaskList("超时任务")
        self.completed_list = CreateTaskList("已完成任务")

        # 添加到列表布局（平分宽度）
        list_layout.addWidget(self.unfinished_list, stretch=1)
        list_layout.addWidget(self.overdue_list, stretch=1)
        list_layout.addWidget(self.completed_list, stretch=1)

        # ========== 整合到主布局 ==========
        main_layout.addWidget(form_widget)
        main_layout.addWidget(list_widget, stretch=1)

    def get_form_data(self):
        """获取表单数据（供逻辑层调用）"""
        return {
            "task_name": self.task_name_edit.text().strip(),
            "deadline_datetime": self.deadline_edit.text(),
            "task_important": self.important_combo.currentText(),
            "task_urgency": self.urgency_combo.currentText(),
            "task_label": self.label_edit.text().strip(),
            "task_category": self.category_combo.currentText()
        }

    def clear_form_data(self):
        """清空表单数据"""
        self.task_name_edit.clear()
        self.deadline_edit.setDateTime(QDateTime.currentDateTime().addDays(1))
        self.important_combo.setCurrentIndex(1)
        self.urgency_combo.setCurrentIndex(1)
        self.label_edit.clear()
        self.category_combo.setCurrentIndex(0)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    # 创建主UI
    ui = TaskFormUI()
    # 绑定逻辑层（串联UI和业务层）
    logic = TaskFormLogic(ui)
    # 显示窗口
    ui.show()
    sys.exit(app.exec_())
```

### 第三步：运行验证（完整调用链路）
1.
运行
`main_pyqt.py`，会弹出带表单 + 三个列表的窗口；
2.
填写表单（任务名、截止时间等），点击「添加任务」：
- 表单数据传递到
`TaskFormLogic` → 调用
`TaskListManager.add_task()`；
- `TaskListManager`
处理业务逻辑 → 调用
`TaskPersistence`
保存到JSON；
- 逻辑层调用
`refresh_task_items` → `CreateTaskList`
创建
`TaskItemUI`
并显示；
3.
点击任务项的「完成 / 删除」按钮：
- `TaskItemUI`
抛出信号 → `CreateTaskList`
转发 → `TaskFormLogic`
接收；
- 逻辑层调用
`TaskListManager`
处理业务 → 刷新UI；
4.
重启程序，任务会从
`data / tasks.json`
自动加载。

### 核心串联逻辑总结
| 模块 | 作用 | 调用关系 |
| ------ | ------ | ---------- |
| `task_item_ui.py` | 单个任务项UI，抛信号 | 被
`TaskList.py`
创建，信号转发到逻辑层 |
| `TaskList.py` | 列表容器，管理多个TaskItemUI | 被主UI创建，转发TaskItemUI的信号 |
| `task_list_manager.py` | 任务业务逻辑 | 被
`task_form_logic.py`
调用，处理增删改查 |
| `task_form_logic.py` | 中间层 | 绑定UI信号 → 调用业务层 → 刷新UI |
| `task_persistence.py` | 持久化 | 被
`task_list_manager.py`
调用，处理JSON读写 |

整个链路完全解耦：UI只负责显示和抛信号，业务层只负责逻辑，持久化只负责IO，修改任意模块都不会影响其他模块，模块化极致清晰。