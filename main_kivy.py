from kivy.app import App
from kivy.uix.screenmanager import ScreenManager
from ui_kivy.main_screen import MainScreen
from core.base_service import BaseService
from utils.logger import AppLogger
from config.app_config import AppConfig

class MobileTaskService(BaseService):
    def _init_server(self):
        self.logger = AppLogger.get_logger("MobileTaskService")


    def start(self):
        self.logger.info("移动端任务服务启动")


    def stop(self):
        self.logger.info("移动端任务服务停止")

class TaskPilotApp(App):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.config = AppConfig()
        self.service = MobileTaskService()


    def build(self):
        """ 构建应用界面 """
        # 创建屏幕管理器
        sm = ScreenManager()

        # 创建主屏幕并添加到管理器
        main_screen = MainScreen(name="main", service=self.service)
        main_screen.start_service()
        sm.add_widget(main_screen)
        return sm


if __name__ == "__main__":
    TaskPilotApp().run()