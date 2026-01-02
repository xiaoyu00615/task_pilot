from PyQt5.QtCore import pyqtSignal
from PyQt5.QtWidgets import QWidget, QGroupBox, QListWidget, QVBoxLayout, QListWidgetItem
from .task_item_ui import TaskItemUi

# 创建任务的外部列表
class CreateTaskList(QWidget):
    task_completed = pyqtSignal(int)
    task_deleted = pyqtSignal(int)

    def __init__(self,title,parent=None):
        super().__init__(parent)
        self.title = title

        self._init_ui()


    def _init_ui(self):
        # 列表组
        self.group_box = QGroupBox(self.title)
        self.group_box.setStyleSheet("""
            QGroupBox {
                border:2px solid #000;
                border-radius:5px;
                margin-top:10px;
            }
        """)

        # 列表控件
        self.task_list = QListWidget()
        self.task_list.setMinimumWidth(220)
        self.task_list.setMinimumHeight(400)
        # self.task_list.addItems("示例任务")

        # 布局
        # 分组创建 - 垂直布局
        group_layout = QVBoxLayout(self.group_box)
        # 添加进分组
        group_layout.addWidget(self.task_list)
        # 管理内部控件
        self.setLayout(QVBoxLayout())
        # 把整个CreateTaskList 进行垂直排列
        self.layout().addWidget(self.group_box)

    # === 刷新逻辑嵌套 ===
    def add_task_item(self,task_data:dict,column_index:int=1):
        list_item = QListWidgetItem()
        task_item_ui = TaskItemUi(task_data,self,column_index)

        task_item_ui.task_completed.connect(self.task_completed.emit)
        task_item_ui.task_deleted.connect(self.task_deleted.emit)

        # 设置大小
        list_item.setSizeHint(task_item_ui.sizeHint())
        # 添加到列表
        self.task_list.addItem(list_item)
        self.task_list.setItemWidget(list_item,task_item_ui)

    def add_task_items(self,task_list:list):
        self.clear_all_items()

        for idx,task_data in task_list:
            # print(task_list,"add_task_item")
            self.add_task_item(task_data,idx + 1)

    def clear_all_items(self):
        self.task_list.clear()

    def refresh_task_items(self, new_task_list: list):
        """
        全量刷新列表 + 保留选中状态
        """
        # ========== 1. 刷新前：记录当前选中的任务ID ==========
        selected_task_ids = set()
        # 遍历当前列表，收集选中项的task_id
        for i in range(self.task_list.count()):
            item = self.task_list.item(i)
            widget = self.task_list.itemWidget(item)
            if item.isSelected() and hasattr(widget, "task_id"):
                selected_task_ids.add(widget.task_id)

        # ========== 2. 保存滚动条位置（优化体验） ==========
        scroll_pos = self.task_list.verticalScrollBar().value()

        # ========== 3. 全量刷新：清空 + 重新添加 ==========
        self.task_list.clear()
        for idx, task_data in enumerate(new_task_list):
            self.add_task_item(task_data, column_index=idx + 1)

        # ========== 4. 刷新后：恢复选中状态 ==========
        # 遍历新添加的项，找到之前选中的ID并设置选中
        for i in range(self.task_list.count()):
            item = self.task_list.item(i)
            widget = self.task_list.itemWidget(item)
            if hasattr(widget, "task_id") and widget.task_id in selected_task_ids:
                item.setSelected(True)

        # ========== 5. 恢复滚动条位置 ==========
        self.task_list.verticalScrollBar().setValue(scroll_pos)