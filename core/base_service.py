from abc import ABC,abstractmethod
from config.app_config import AppConfig

# 抽象服务基类，封装通用业务逻辑接口，两端复用
class BaseService(ABC):
    def __init__(self):
        self.config = AppConfig()
        self._init_service()

    # 这是什么意思？
    @abstractmethod
    def _init_service(self):
        # 服务初始化
        pass


    @abstractmethod
    def start(self):
        # 启动服务
        pass


    @abstractmethod
    def stop(self):
        #停止服务
        pass
