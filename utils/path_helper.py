import os
import sys
from config.app_config import AppConfig

# 跨端路径工具，适配PC/移动端路径差异
class PathHelper:
    @classmethod
    def get_app_root(cls) -> str:
        """获取应用根目录（适配打包后/开发环境）"""
        if getattr(sys, 'frozen', False):
            # 打包后环境（exe/apk）
            return os.path.dirname(sys.executable)
        # 开发环境
        return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    @classmethod
    def get_log_dir(cls) -> str:
        """获取日志目录"""
        return os.path.join(cls.get_app_root(), "logs")

    @classmethod
    def get_config_dir(cls) -> str:
        """获取配置目录"""
        return os.path.join(cls.get_app_root(), "configs")