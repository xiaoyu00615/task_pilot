import json
import os
from datetime import datetime
import shutil
# 任务持久性
class TaskPersistence:
    _TASK_LISTS = {
        "unfinished_list":[],
        "overdue_list":[],
        "completed_list":[]
    }

    def __init__(self,json_file_path = None):
        if json_file_path is None:
            # 获取当前文件的绝对路径
            current_file_path = os.path.abspath(__file__)
            # 多端兼容的写法
            # os.path.dirname - 取掉一级目录 执行两次为在项目根目录
            # __file__ 转换为绝对路径
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(current_file_path)))
            # 拼接文件夹
            data_dir = os.path.join(base_dir,'data')
            # 拼接文件路径
            self.json_file = os.path.join(data_dir,'tasks.json')


    # 确保文件夹存在
    def _ensure_dir_exists(self):
        # 确保存储文件夹存在
        dir_path = os.path.dirname(self.json_file)
        if not os.path.exists(dir_path):
            os.makedirs(dir_path)


    # 保存任务
    def save_task(self,all_tasks_data):
        """
        保存任务到 json 文件
        :param all_tasks_data: 任务项
        :return: 是否保存成功
        """
        self._ensure_dir_exists()
        try:
            # 打开文件，w -> 覆盖写入
            with open(self.json_file,'w',encoding="utf-8") as f:
                # 写入的内容,操作文件,中文正常显示,缩进4个空格
                json.dump(all_tasks_data,f,ensure_ascii=False,indent=4)
            print("文件保存成功")
            return True
        except Exception as e:
            print(e)
            return False


    def load_task(self):
        """
        读取任务
        :return: list
        """
        if not os.path.exists(self.json_file):
            print(f"未找到任务文件：{self.json_file},请创建新文件")
            return self._TASK_LISTS.copy()

        try:
            with open(self.json_file,"r",encoding="utf-8") as f:
                tasks_data = json.load(f)

            # 确保加载数据时正确的字典格式
            if not isinstance(tasks_data,dict):
                raise TypeError("JSON 文件内容不是一个有效的字典")

            # 确保字典包含所有键
            for key in self._TASK_LISTS.keys():
                if key not in tasks_data or not isinstance(tasks_data[key],list):
                    tasks_data[key] = []

            total_tasks = sum(len(lst) for lst in tasks_data.values())
            print(f"成功加载数据，总计{total_tasks}个任务")
            return tasks_data

        except (json.JSONDecodeError,TypeError):
            print("Json文件格式错误")
            self.backup_task()
            return self._TASK_LISTS.copy()

        except Exception as e:
            print(f"加载任务失败：{e}")
            self.backup_task()
            return self._TASK_LISTS.copy()


    # 备份文件
    def backup_task(self):
        if not os.path.exists(self.json_file):
            return False

        backup_file = f'{self.json_file}.bak_{datetime.now().strftime("%Y%m%d%H%M%S")}'
        try:

            shutil.copy(self.json_file,backup_file)
            print(f"文件已备份到：{backup_file}")
            return True

        except Exception as e:
            print(f"备份任务失败:{e}")
            return False

    # 保存任务主程序
    def add_task(self,task,status):
        list_name = f"{status}_list"
        if list_name not in self._TASK_LISTS:
            print(f"错误状态，不属于任何状态：{status}")
            return False

        all_data = self.load_task()
        all_data[list_name].append(task)
        return self.save_task(all_data)


    # 删除任务，列表ID，状态
    def remove_task(self,task_id,status):
        list_name = f"{status}_list"
        if list_name not in self._TASK_LISTS:
            print(f"错误状态:{status}")
            return False

        all_list = self.load_task()
        task_list = all_list[list_name]
        for i,task in enumerate(task_list):
            if task.get('id') == task_id:
                del all_list[list_name][i]
                print(f"任务ID{task_id} 已从 {list_name} 中删除")
                return self.save_task(all_list)

        print(f"在 {list_name} 中未找到ID 为 {task_id} 的任务")
        return False


    # 获取任务列表
    def get_task_list(self,status):
        list_name = f"{status}_list"
        if list_name not in self._TASK_LISTS:
            print(f"错误状态：{status}")
            return []
        all_data = self.load_task()
        return all_data.get(list_name,[])