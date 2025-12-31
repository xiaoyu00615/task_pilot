# 全局配置类，定义应用基础信息、常量、共两端使用
class AppConfig:
    # 应用基础信息
    APP_NAME = "TaskPilot"
    # 版本号
    APP_VERSION = "1.0.0"


    # 通用常量
    # 语言
    DEFAULT_LANG = "zh_CN"


    # 这个是什么意思?
    @classmethod
    def get_config(cls,key:str):
        if hasattr(cls,key):
            return getattr(cls,key)
        return None