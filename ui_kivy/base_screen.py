from kivy.uix.screenmanager import Screen
from utils.logger import AppLogger
from config.app_config import AppConfig

class BaseScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.logger = AppLogger.get_logger(self.__class__.__name__)
        self._init_ui()
        self._init_event()


    def _init_ui(self):
        """" 初始化UI框架(子类可重写) """
        pass


    def _init_event(self):
        """" 初始化事件绑定(子类可重写) """
        pass


    def on_enter(self):
        """" 屏幕进入事件(通用处理) """
        self.logger.info(f"进入{self.name}屏幕")


    def on_leave(self):
        """" 屏幕离开事件(通用处理) """
        self.logger.info(f"离开{self.name}屏幕")
