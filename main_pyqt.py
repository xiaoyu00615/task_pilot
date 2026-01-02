import sys
from PyQt5.QtWidgets import QApplication,QMainWindow
from core.base_service import BaseService
from ui_pyqt.logic.task_form_logic import TaskFormLogic
from utils.logger import AppLogger
from PyQt5.QtWidgets import QWidget, QFormLayout, QComboBox, QDateTimeEdit, QLineEdit, QPushButton, QVBoxLayout, \
    QHBoxLayout, QListWidget
from PyQt5.QtCore import QDateTime
from config.app_config import AppConfig
from map.data_map import DataMap
from config.pc_config import PcConfig
from ui_pyqt.widgets.task_list import CreateTaskList

class MainWindow(QMainWindow):
    def __init__(self,logic,parent=None):
        super().__init__(parent)

        self.logic = logic

        # 1.设置窗口的标题和大小
        self.setWindowTitle(f"{AppConfig.get_config('APP_NAME')} - MainWindow")
        self.resize(PcConfig.MAIN_WINDOW_WIDTH, PcConfig.MAIN_WINDOW_HEIGHT)

        # 2.创建现有的UI 内容
        self.task_form_ui = TaskFormUI()

        # 3.将UI设置为QMainWindow的中心控件
        self.setCentralWidget(self.task_form_ui)

        # 4.添加菜单栏、工具等


    def closeEvent(self,event):
        self.logic.stop_refresh_timer()
        event.accept()


class TaskFormUI(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)

        self.task_name = None
        self.task_label = None
        self.task_urgency = None
        self.task_category = None
        self.task_submit = None

        self._init_ui()


    def _init_ui(self):
        # 可添加业务组件（如按钮、列表等），仅框架无需实现
        # 水平布局
        self.main_layout = QHBoxLayout(self)

        # === 左侧表单 ===
        self.form_container = QWidget()
        self.form_container.setFixedWidth(255)
        # 设置表单布局
        self.form_layout = QFormLayout(self.form_container)
        self.add_form_items()

        # 设置表单间距
        # 控件间间距
        self.form_layout.setSpacing(10)
        # 表单上下左右距离
        self.form_layout.setContentsMargins(10, 10, 10, 10)
        # 表单占 1份 宽度
        self.main_layout.addWidget(self.form_container, stretch=1)

        # === 右侧表单 ===
        self.list_container = QWidget()
        self.list_layout = QHBoxLayout(self.list_container)
        self.list_layout.setContentsMargins(0,0,0,0)

        self.unfinished_list = CreateTaskList("未完成任务")
        self.overdue_list = CreateTaskList("已超时任务")
        self.completed_list = CreateTaskList("已完成任务")

        # 添加
        self.list_layout.addWidget(self.unfinished_list)
        self.list_layout.addWidget(self.overdue_list)
        self.list_layout.addWidget(self.completed_list)

        # 添加布局
        self.main_layout.addWidget(self.list_container, stretch=1)

    def add_form_items(self):
        # 其它表单项
        self.task_name = QLineEdit()
        self.task_name.setPlaceholderText("请输入任务名称")
        self.task_name.setStyleSheet("""

        """)
        self.form_layout.addRow("事务名称", self.task_name)

        # 创建时间控件
        self.deadline_datetime = QDateTimeEdit()
        # 设置默认时间
        default_time = QDateTime.currentDateTime().addSecs(1800)
        # 设置默认时间
        self.deadline_datetime.setDateTime(default_time)
        # 设置时间格式
        self.deadline_datetime.setDisplayFormat("yyyy-MM-dd HH:mm:ss")

        # 添加到表单布局
        self.form_layout.addRow('截止时间:', self.deadline_datetime)

        # 重要度度
        self.task_important = QComboBox()
        # 添加选项
        self.task_important.addItems(DataMap.ImportantLevel)
        # 添加默认项
        self.task_important.setCurrentIndex(0)
        self.form_layout.addRow("重要程度", self.task_important)

        # 创新下拉菜单对象 - 紧急度
        self.task_urgency = QComboBox()
        # 下拉菜单添加选项
        (self.task_urgency.addItems(DataMap.UrgencyLevel))
        # 默认选择项
        self.task_urgency.setCurrentIndex(0)
        self.form_layout.addRow("紧急程度:", self.task_urgency)

        # 标签
        self.task_label = QComboBox()
        self.task_label.addItems(DataMap.LabelChoose)
        self.task_label.setCurrentIndex(0)
        self.form_layout.addRow("选择标签：", self.task_label)

        # 类别
        self.task_category = QComboBox()
        self.task_category.addItems(DataMap.CategoryChoose)
        self.task_category.setCurrentIndex(0)
        self.form_layout.addRow("选择类别：", self.task_category)

        # 创建任务
        self.task_submit = QPushButton("添加任务")
        # self.task_submit.setStyleSheet("""""")
        self.form_layout.addRow(self.task_submit)

    # 获取表单数据
    def get_form_data(self):
        task_name = self.task_name.text().strip()
        deadline_datetime = self.deadline_datetime.dateTime().toString("yyyy-MM-dd HH:mm:ss")
        task_important = self.task_important.currentText()
        task_urgency = self.task_urgency.currentText()
        task_label = self.task_label.currentText()
        task_category = self.task_category.currentText()
        return {
            "task_name": task_name,
            "deadline_datetime": deadline_datetime,
            "task_important": task_important,
            "task_urgency": task_urgency,
            "task_label": task_label,
            "task_category": task_category,
        }

    def clear_form_data(self):
        self.task_name.clear()
        self.deadline_datetime.setDateTime(QDateTime.currentDateTime().addSecs(1800))
        self.task_important.setCurrentIndex(0)
        self.task_urgency.setCurrentIndex(0)
        self.task_label.setCurrentIndex(0)
        self.task_category.setCurrentIndex(0)

def load_qss(file_path):
    """自定义函数：读取外部.qss样式文件"""
    try:
        # 以UTF-8编码读取文件（避免中文乱码）
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()  # 返回读取到的样式字符串
    except FileNotFoundError:
        # 如果文件找不到，打印提示并返回空字符串（避免程序崩溃）
        print(f"错误：找不到样式文件 {file_path}")
        return ""
    except Exception as e:
        print(f"读取样式文件失败：{e}")
        return ""


class TaskService(BaseService):

    def _init_service(self):
        self.logger = AppLogger.get_logger("TaskService")


    def start(self):
        self.logger.info("PC端任务服务启动")


    def stop(self):
        self.logger.info("PC端任务服务停止")



if __name__ == "__main__":
    # 初始化PyQt应用
    app = QApplication(sys.argv)

    global_style = load_qss('qss/style.qss')

    label_style = load_qss('qss/label.qss')
    combined_style = global_style + "\n" + label_style
    app.setStyleSheet(combined_style)

    temp_ui = TaskFormUI()
    service = TaskService()
    logic = TaskFormLogic(temp_ui,service)


    main_window = MainWindow(logic)

    service = TaskService()
    logic = TaskFormLogic(main_window.task_form_ui,service)
    main_window.logic = logic

    main_window.show()

    # 运行应用
    sys.exit(app.exec_())
