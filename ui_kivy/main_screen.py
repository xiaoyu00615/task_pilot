from ui_kivy.base_screen import BaseScreen
from core.base_service import BaseService

class MainScreen(BaseScreen):
    def __init__(self,service:BaseService,**kwargs):
        self.service = service
        super().__init__(**kwargs)


    def _init_ui(self):
        """" 重写初始化UI(业务界面框架) """
        super()._init_ui()
        # 业务UI框架 (kv文件配合实现)


    def _init_event(self):
        """" 重写初始化事件(业务交互) """
        super()._init_event()


    def start_service(self):
        """" 启动核心服务 """
        self.service.start()
        self.logger.info("移动端主服务已启动")


