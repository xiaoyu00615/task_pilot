from datetime import datetime
from time import process_time_ns

from PyQt5.QtWidgets import QMessageBox
from docutils.nodes import status

from utils.logger import AppLogger
from ui_pyqt.logic import task_list_manager
from PyQt5.QtCore import QTimer
from config.pc_config import PcConfig,PriorityConfig,UrgencyTimeMap
from utils.public import PublicUtils
from utils.calculate_math import CalculatorMath

class TaskFormLogic:
    def __init__(self, ui , service):
        self.ui = ui
        # print(ui)
        self.service = service
        self.task_list_manager = task_list_manager.TaskListManager()
        self.logger = AppLogger.get_logger(self.__class__.__name__)
        # 连接顶层按钮的信号
        self._bind_events()

        # 刷新逻辑
        # 创建并启动定时器
        self.refresh_timer = QTimer(self.ui)
        self.refresh_timer.setInterval(PcConfig.REFRESH_TIME)
        self.refresh_timer.timeout.connect(self._refresh_all_lists)
        # 启动定时器
        self.refresh_timer.start()

        # 首次加载
        self._refresh_all_lists()


    def _bind_events(self):
        self.ui.task_submit.clicked.connect(self.on_task_submit)

        self.ui.unfinished_list.task_completed.connect(self._handle_task_completed)
        self.ui.unfinished_list.task_deleted.connect(self._handle_task_deleted)

        self.ui.overdue_list.task_completed.connect(self._handle_task_completed)
        self.ui.overdue_list.task_deleted.connect(self._handle_task_deleted)

        self.ui.completed_list.task_completed.connect(self._handle_task_completed)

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

        # print(form_data)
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

    def _handle_task_completed(self,task_id):
        # print(f"逻辑层接收到任务{task_id}完成信号")
        self.task_list_manager.mark_task_as_completed(task_id)
        # 刷新UI
        self._refresh_all_lists()

    def _handle_task_deleted(self,task_id):
        # print(f"逻辑成接收到的任务{task_id}删除的信号")
        self.task_list_manager.remove_task(task_id)
        # 刷新UI
        self._refresh_all_lists()



    def _refresh_all_lists(self):

        # 批量更新所有任务的状态
        self.task_list_manager.update_all_task_status()

        self.task_list_manager.auto_adjust_all_urgencies()

        # 获取各任务状态
        unfinished_tasks = self.task_list_manager.get_tasks_by_status("unfinished")
        overdue_tasks = self.task_list_manager.get_tasks_by_status('overdue')
        completed_tasks = self.task_list_manager.get_tasks_by_status('completed')


        # 对未完成、超期任务执行紧急度自动调整
        unfinished_tasks_sorted = self._sort_by_four_quadrant(unfinished_tasks)
        overdue_tasks_sorted = self._sort_by_four_quadrant(overdue_tasks)

        # 已完成列排序
        completed_tasks_sorted = sorted(
            completed_tasks,
            key=lambda x:x.get('complete_time',0),
            reverse=True
        )


        # print(unfinished_tasks)
        # print(overdue_tasks)
        # print(completed_tasks)
        self.ui.unfinished_list.refresh_task_items(unfinished_tasks_sorted)
        self.ui.overdue_list.refresh_task_items(overdue_tasks_sorted)
        self.ui.completed_list.refresh_task_items(completed_tasks_sorted)


    # 确保在窗口关闭后停止定时器
    def stop_refresh_timer(self):
        if self.refresh_timer and self.refresh_timer.isActive():
            self.refresh_timer.stop()


    def _sort_by_four_quadrant(self,tasks):
        """
       按四象限法则对任务列表进行排序。
       排序优先级：
       1. 象限优先级：重要且紧急 > 重要不紧急 > 紧急不重要 > 不重要不紧急
       2. 象限内排序：剩余时间少 > 重要度高 > 紧急度高
       """
        if not tasks:
            return []

        # 定义一个函数用于为每个任务生成排序的key
        def get_sort_key(task):
            important = PublicUtils.extract_integers(task.get("important", 1))  # 重要度：4 > 1
            urgency = PublicUtils.extract_integers(task.get("urgency", 5))  # 紧急度：1 < 3
            # print(task)
            # print(type(important),important,type(urgency),urgency,"type排序")
            print(f"任务ID {task['id']}: 原始重要度='{important}', 提取出的数值={important}")
            # 计算剩余时间（秒）
            deadline_ts = CalculatorMath.tr_time_date(task.get('deadline', datetime.now()))
            remaining_time = (deadline_ts - datetime.now()).total_seconds()

            # 排序优先级：重要度（降序）→ 紧急度（升序）→ 剩余时间（升序）
            return (
                -important,  # 重要度大的（如4），对应的负数更小，会排在前面
                urgency,  # 紧急度小的（如1），数值更小，会排在前面
                remaining_time  # 剩余时间少的，数值更小，会排在前面
            )

        sorted_tasks = sorted(tasks, key=get_sort_key)
        print("排序后的任务列表:", [f"ID{item['id']}(重要度字段:{item['important']})" for item in sorted_tasks])
        print("--- 排序结束 ---\n")

        return sorted(tasks, key=get_sort_key)
