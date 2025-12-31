from PyQt5.QtWidgets import QWidget, QGroupBox, QListWidget, QVBoxLayout, QListWidgetItem
from .task_item_ui import TaskItemUi

# 创建任务的外部列表
class CreateTaskList(QWidget):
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
        self.task_list.setMinimumWidth(200)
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
    def add_task_item(self,task_data:dict):
        list_item = QListWidgetItem()
        task_item_ui = TaskItemUi(task_data,self)

        # 设置大小
        list_item.setSizeHint(task_item_ui.sizeHint())
        # 添加到列表
        self.task_list.addItem(list_item)
        self.task_list.setItemWidget(list_item,task_item_ui)

    def add_task_items(self,task_list:list):
        self.clear_all_items()
        for task_data in task_list:
            # print(task_list,"add_task_item")
            self.add_task_item(task_data)

    def clear_all_items(self):
        self.task_list.clear()


    def refresh_task_items(self,task_list:list):
        # print(task_list,"刷新渲染")
        self.add_task_items(task_list)
    # === 刷新逻辑结束 ===