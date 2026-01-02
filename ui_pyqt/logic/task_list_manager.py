import time

from win32comext.shell.demos.servers.folder_view import tasks

from ui_pyqt.utils.task_persistence import TaskPersistence
from datetime import datetime
from config.pc_config import PriorityConfig,UrgencyTimeMap
from utils.calculate_math import CalculatorMath

class TaskListManager:
    # 处理增删改查

    def __init__(self,persistence:TaskPersistence=None):
        self.all_tasks = []
        # 注入持久化工具解耦
        self.persistence = persistence or TaskPersistence()
        #启动自动加载任务
        self._load_tasks()


    def add_task(self,task_name,deadline,important,urgency,label,category):
        """
        添加一个任务
        :param task_name:
        :param deadline:
        :param important:
        :param urgency:
        :param label:
        :param category:
        :return:
        """
        new_task_id = max((task.get("id",0) for task in self.all_tasks), default=0) + 1
        print(self.all_tasks,"self.all_tasks")
        task = {
            "id" : new_task_id,
            "task_name" : task_name,
            "deadline" : deadline,
            "important" : important,
            "urgency" : urgency,
            "label" : label,
            "category" : category,
            "status":'unfinished',
            "create_time":datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        print(f"准备添加新任务：{task}")
        # 保存

        # 调用持久化储存
        if self.persistence.add_task(task,"unfinished"):
            self.all_tasks.append(task)
            print("任务添加成功")
        else:
            print("任务添加失败，持久化存储未更新")

    def _update_task_status(self,task):
        """
        更新任务状态（判断是否超时）
        :param task:
        :return:
        """
        if task.get("status") == 'completed':
            return

        try:
            deadline_dt = datetime.strptime(task["deadline"], "%Y-%m-%d %H:%M:%S")
            # 三元运算  true if 条件 else   ... if ... else ...
            task['status'] = "overdue" if datetime.now() > deadline_dt else "unfinished"
        except Exception as e:
            print(f"解析任务ID{task.get('id')}的时间发生错误:{e}")
            task['status'] = 'unfinished'


    def remove_task(self,task_id):
        """
        删除一个任务
        :param task_id:
        :return:
        """
        task_to_remove = None
        for task in self.all_tasks:
            if task.get("id",0) == task_id:
                task_to_remove = task
                break

        if not task_to_remove:
            print(f"未找到ID为{task_id}的任务")
            return False

        # 在删除前，确保任务状态时最新的
        self._update_task_status(task_to_remove)

        # 持久化中删除
        current_status = task_to_remove.get("status")
        if self.persistence.remove_task(task_id,current_status):
            self.all_tasks.remove(task_to_remove)
            print(f"任务ID{task_id}删除成功")
            return True
        else:
            print(f"任务ID{task_id}删除失败，持久化未更新")
            return False


    # === 辅助方法 ===
    def _load_tasks(self):
        """
        加载任务
        :return:
        """
        print("=== 开始加载任务 ===")
        grouped_data = self.persistence.load_task()

        self.all_tasks.clear()

        list_names = ["unfinished_list","overdue_list",'completed_list']



        for list_name in list_names:
            tasks_in_list = grouped_data.get(list_name,[])
            print(f"  - 从 {list_name} 中加载了 {len(tasks_in_list)} 个任务。")
            self.all_tasks.extend(tasks_in_list)

        total_loaded = len(self.all_tasks)
        print(f"--- 加载完成，内存中总共有 {total_loaded} 个任务。 ---")

    def get_tasks_by_status(self, status):
        """
        遍历全部任务
        :param status:  筛选那个一状态
        :return: 一个分类的 list
        """
        return [task for task in self.all_tasks if task['status'] == status]


    def mark_task_as_completed(self,task_id):
        task_to_complete = None
        old_status = None

        for task in self.all_tasks:
            if task.get('id') == task_id:
                task_to_complete = task
                old_status = task.get('status')
                break

        if not task_to_complete:
            print(f"未找到要标记为完成的任务ID:{task_id}")
            return

        # 在标记完成前，确保任务状态是最新的
        self._update_task_status(task_to_complete)
        old_status = task_to_complete.get("status")

        # 更新状态
        task_to_complete['status'] = 'completed'

        # 添加新字段 完成时间
        task_to_complete['complete_time'] = time.time()

        # 先从旧缓存删除
        self.persistence.remove_task(task_id,old_status)
        # 再添加到新状态
        self.persistence.add_task(task_to_complete,"completed")

        print(f"任务{task_id} 已被标记为完成")


    def update_all_task_status(self):
        """
        批量更新所有标签状态
        :return:
        """
        # 记录发生改变的任务
        changed_tasks = []

        # 遍历所有任务，更新并记录变化
        for task in self.all_tasks:
            old_status = task.get('status')
            self._update_task_status(task)
            new_status = task.get('status')

            # 如果状态发生了变化，记录下来
            if old_status != new_status and old_status is not None:
                changed_tasks.append((task,old_status,new_status))


        # 对状态改变的任务，同步到持久化存储
        for task,old_status,new_status in changed_tasks:
            # 旧状态删除
            self.persistence.remove_task(task.get('id'),old_status)
            # 添加到新状态的列表中
            self.persistence.add_task(task,new_status)
            print(f"任务ID:{task['id']} 状态从 {old_status} -> {new_status} 已同步到存储")

    def auto_adjust_all_urgencies(self):
        """
        自动调整所有未完成和已超时任务的紧急度，并保存。
        """
        print("开始自动调整所有任务的紧急度...")
        current_time = datetime.now()

        # 遍历管理器中所有的任务
        for task in self.all_tasks:
            task_id = task.get('id', 0)
            status = task.get('status', "unfinished")

            # 只处理未完成和已超时的任务
            if status not in ['unfinished', 'overdue']:
                continue

            try:
                deadline_ts = CalculatorMath.tr_time_date(task.get('deadline', current_time))
            except Exception as e:
                print(f"任务ID{task_id}截止时间转换失败:{e}，跳过调整。")
                continue

            remaining_time_seconds = (deadline_ts - current_time).total_seconds()

            # ... (这里的紧急度计算逻辑保持不变) ...
            target_urgency = PriorityConfig.MAX_URGENCY_LEVEL
            if remaining_time_seconds < 0:
                target_urgency = PriorityConfig.MIN_URGENCY_LEVEL
            elif remaining_time_seconds <= UrgencyTimeMap.LEVEL_1_MAX:
                target_urgency = 1
            elif remaining_time_seconds <= UrgencyTimeMap.LEVEL_2_MAX:
                target_urgency = 2
            elif remaining_time_seconds <= UrgencyTimeMap.LEVEL_3_MAX:
                target_urgency = 3
            elif remaining_time_seconds <= UrgencyTimeMap.LEVEL_4_MAX:
                target_urgency = 4
            elif remaining_time_seconds <= UrgencyTimeMap.LEVEL_5_MAX:
                target_urgency = 5
            elif remaining_time_seconds <= UrgencyTimeMap.LEVEL_6_MAX:
                target_urgency = 6
            elif remaining_time_seconds <= UrgencyTimeMap.LEVEL_7_MAX:
                target_urgency = 7
            elif remaining_time_seconds <= UrgencyTimeMap.LEVEL_8_MAX:
                target_urgency = 8
            elif remaining_time_seconds <= UrgencyTimeMap.LEVEL_9_MAX:
                target_urgency = 9

            task['urgency'] = str(target_urgency)  # 建议存为字符串，保持一致性

        # ========== 核心修改在这里 ==========
        # 1. 准备要保存的数据（从扁平化列表转换为分组字典）
        data_to_save = self._prepare_data_for_save()
        # 2. 调用持久化层的 save_task 方法
        self.persistence.save_task(data_to_save)
        # ====================================

        print("所有任务紧急度已调整完毕，并已保存到JSON文件。")

    def _prepare_data_for_save(self):
        """
        将扁平化的 self.all_tasks 列表，转换为 TaskPersistence 需要的分组字典格式。
        """
        # 创建一个空的分组字典模板
        grouped_data = {
            "unfinished_list": [],
            "overdue_list": [],
            "completed_list": []
        }

        # 遍历所有任务，根据其 status 字段放入对应的列表
        for task in self.all_tasks:
            status = task.get('status', 'unfinished')  # 获取任务状态，默认为 unfinished
            list_name = f"{status}_list"

            # 确保状态是有效的，防止出现奇怪的列表名
            if list_name in grouped_data:
                grouped_data[list_name].append(task)

        return grouped_data