import logging
import os
from utils.path_helper import PathHelper

# 跨端日志工具，统一日志格式和存储路径
class AppLogger:
    _logger = None

    @classmethod
    def get_logger(cls, name: str = "TaskPilot") -> logging.Logger:
        if cls._logger is None:
            # 创建日志目录
            log_dir = PathHelper.get_log_dir()
            os.makedirs(log_dir, exist_ok=True)
            # 配置日志
            log_file = os.path.join(log_dir, "app.log")
            logging.basicConfig(
                level=logging.INFO,
                format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
                handlers=[
                    logging.FileHandler(log_file, encoding="utf-8"),
                    logging.StreamHandler()
                ]
            )
            cls._logger = logging.getLogger(name)
        return cls._logger