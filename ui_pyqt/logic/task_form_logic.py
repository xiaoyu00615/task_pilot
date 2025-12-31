from PyQt5.QtWidgets import QMessageBox

from utils.logger import AppLogger
from ui_pyqt.logic import task_list_manager


class TaskFormLogic:
    def __init__(self, ui , service):
        self.ui = ui
        print(ui)
        self.service = service
        self.task_list_manager = task_list_manager.TaskListManager()
        self.logger = AppLogger.get_logger(self.__class__.__name__)
        self._bind_events()

        self._refresh_all_lists()


    def _bind_events(self):
        self.ui.task_submit.clicked.connect(self.on_task_submit)


    def on_task_submit(self):
        form_data = None
        """
        处理表单提交
        :return:
        """
        # 获取表单数据
        try:
            form_data = self.ui.get_form_data()
        except Exception as e:
            QMessageBox.warning(self.ui,f"获取表单数据失败:{e}")

        print(form_data)
        # 效验任务名，为空则不能提交
        if not form_data.get("task_name"):
            QMessageBox.warning(self.ui,"错误","任务名称不能为空")
            return

        # 调用添加任务
        self.task_list_manager.add_task(
            task_name = form_data["task_name"],
            deadline = form_data["deadline_datetime"],
            important = form_data["task_important"],
            urgency = form_data["task_urgency"],
            label = form_data["task_label"],
            category = form_data["task_category"]
        )

        # 刷新UI,恢复初始状态
        if hasattr(self.ui,'clear_form_data'):
            self.ui.clear_form_data()

        self._refresh_all_lists()
        QMessageBox.information(self.ui,"成功","任务添加成功")


    def _refresh_all_lists(self):
        # 获取各任务状态
        unfinished_tasks = self.task_list_manager.get_tasks_by_status("unfinished")
        overdue_tasks = self.task_list_manager.get_tasks_by_status('overdue')
        completed_tasks = self.task_list_manager.get_tasks_by_status('completed')

        # 刷新列表
        # print(unfinished_tasks)
        # print(overdue_tasks)
        # print(completed_tasks)
        self.ui.unfinished_list.refresh_task_items(unfinished_tasks)
        self.ui.overdue_list.refresh_task_items(overdue_tasks)
        self.ui.completed_list.refresh_task_items(completed_tasks)

