
# 这个模块是什么意思？
from abc import ABC,abstractmethod

# 抽象数据模型类，定义通用数据操作接口，两端复用
class BaseModel(ABC):
    def __init__(self):
        self.id == None
        self.create_time = None


    # 这个是什么意思？
    @abstractmethod
    def validate(self) -> bool:
        pass


    @abstractmethod
    def to_dict(self) -> dict:
        """" 对象转化字典（序列化） """
        pass

    @abstractmethod
    def from_dict(self,data:dict) -> dict:
        """" 字段转对象（反序列化） """

