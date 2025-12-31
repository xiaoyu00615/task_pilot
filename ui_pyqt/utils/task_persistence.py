import json
import os
import datetime

# 任务持久性
class TaskPersistence:
    def __init__(self,json_file_path = None):
        if json_file_path is None:
            # 多端兼容的写法
            # os.path.dirname - 取掉一级目录 执行两次为在项目根目录
            # __file__ 转换为绝对路径
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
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
    def save_task(self,task):
        """
        保存任务到 json 文件
        :param task: 任务项
        :return: 是否保存成功
        """
        self._ensure_dir_exists()
        try:
            # 打开文件，w -> 覆盖写入
            with open(self.json_file,'w',encoding="utf-8") as f:
                # 写入的内容,操作文件,中文正常显示,缩进4个空格
                json.dump(task,f,ensure_ascii=False,indent=4)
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
            return []

        try:
            with open(self.json_file,"r",encoding="utf-8") as f:
                tasks = json.load(f)
            print(f"成功加载{len(tasks)}个任务")
            return tasks

        except json.JSONDecodeError:
            print("Json文件格式错误")
            return []

        except Exception as e:
            print(f"加载任务失败：{e}")
            return []


    # 备份文件
    def backup_task(self):
        if not os.path.exists(self.json_file):
            return False

        backup_file = f'{self.json_file}.bak_{datetime.now().strftime("%Y%m%d%H%M%S")}'
        try:
            import shutil
            shutil.copy(self.json_file,backup_file)
            print(f"文件已备份到：{backup_file}")
            return True

        except Exception as e:
            print(f"备份任务失败:{e}")
            return False
