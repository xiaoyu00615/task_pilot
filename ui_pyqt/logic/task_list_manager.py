
from ui_pyqt.utils.task_persistence import TaskPersistence
from datetime import datetime

class TaskListManager:
    # 处理增删改查

    def __init__(self,persistence:TaskPersistence=None):
        self.all_tasks = []
        # 注入持久化工具解耦
        self.persistence = persistence or TaskPersistence()
        #启动自动加载任务
        self._load_tasks()


    def add_task(self,task_name,deadline,important,urgency,label,category):
        task = {
            "id" : len(self.all_tasks) + 1,
            "task_name" : task_name,
            "deadline" : deadline,
            "important" : important,
            "urgency" : urgency,
            "label" : label,
            "category" : category,
            "status":'unfinished',
            "create_time":datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        print(task)
        # 保存
        self.all_tasks.append(task)
        self.persistence.save_task(self.all_tasks)


    def _update_task_status(self,task):
        """
        更新任务状态（判断是否超时）
        :param task:
        :return:
        """
        if task["status"] == 'completed':
            return

        try:
            deadline_dt = datetime.strptime(task["deadline"], "%Y-%m-%d %H:%M:%S")
            # 三元运算  true if 条件 else   ... if ... else ...
            task['status'] = "overdue" if datetime.now() > deadline_dt else "unfinished"
        except Exception as e:
            print(f"解析时间发生错误:{e}")
            task['status'] = 'unfinished'

    # === 辅助方法 ===
    def _load_tasks(self):
        """
        加载任务
        :return:
        """
        self.all_tasks = self.persistence.load_task()
        self._fix_task_ids()

    def _fix_task_ids(self):
        """
        修复任务ID
        :return:
        """
        for idx,task in enumerate(self.all_tasks):
            task["id"] = idx + 1
    # === 复制方法结束 ===

    def get_tasks_by_status(self, status):
        """
        遍历全部任务
        :param status:  筛选那个一状态
        :return: 一个分类的 list
        """
        for task in self.all_tasks:
            # 更新任务
            self._update_task_status(task)

        return [task for task in self.all_tasks if task['status'] == status]

