from PyQt5.QtCore import pyqtSignal,QSize
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QSizePolicy, QProgressBar, QHBoxLayout
from utils.calculate_math import CalculatorMath
from config.pc_config import PcConfig
from utils.public import PublicUtils
from map.data_map import DataMap

class TaskItemUi(QWidget):


    def __init__(self,task_data:dict,parent=None):
        super().__init__(parent)
        self.task_data = task_data
        self.task_id = task_data.get("id",0)
        self._init_ui()


    def _init_ui(self):
        # 计算紧急度索引
        urgency_level = self.task_data.get("urgency", "未提取数据")
        urgency_index = PublicUtils.extract_integers(urgency_level)

        # 水平布局
        main_container_layout = QHBoxLayout()
        main_container_layout.setContentsMargins(5,15,5,15)
        main_container_layout.setSpacing(12)

        urgency_block = QLabel()
        urgency_block.setFixedSize(8, CalculatorMath.calculator_num(PcConfig.TASK_ITEM_HEIGHT,80))
        urgency_block.setStyleSheet(f"""
                   background-color: #{DataMap.UrgencyLevelColor.get(urgency_index,"#000")};
                   border-radius: 4px;
               """)
        main_container_layout.addWidget(urgency_block)


        # 垂直布局
        main_layout = QVBoxLayout()

        # main_layout.setContentsMargins(0,5,0,5)
        main_layout.setSpacing(5)



        # 任务项
        self.task_name = QLabel(f'{self.task_id}、{self.task_data.get("task_name", "未命名")}')
        # 水平自适应，垂直固定
        # self.task_name.setSizePolicy(QSizePolicy.Expanding,QSizePolicy.Fixed)
        # 设置样式
        self.task_name.setObjectName("title_item_label")
        main_layout.addWidget(self.task_name)

        # 重要度
        self.task_important = QLabel(f'重要度：{self.task_data.get("important","未提取数值")}')
        self.task_important.setObjectName("ordinary_item_label")
        main_layout.addWidget(self.task_important)

        # 紧急度

        self.task_urgency = QLabel(f'紧急度：{urgency_level}')
        self.task_urgency.setObjectName("ordinary_item_label")

        self.task_urgency.setStyleSheet(f"""
            color:#{DataMap.UrgencyLevelColor.get(urgency_index,"#000")};
        """)
        main_layout.addWidget(self.task_urgency)

        # 标签
        self.task_label = QLabel(f'标签：{self.task_data.get("label","未提取数据")}')
        self.task_label.setObjectName("ordinary_item_label")
        main_layout.addWidget(self.task_label)

        # 类别
        self.task_category = QLabel(f'类别：{self.task_data.get("category","未提取数据")}')
        self.task_category.setObjectName("ordinary_item_label")
        main_layout.addWidget(self.task_category)

        # 创建时间
        self.task_create_time = QLabel(f"创建时间：{self.task_data.get('create_time','未提取数据')}")
        self.task_create_time.setObjectName("ordinary_item_label")
        self.task_create_time.setStyleSheet(f"""
            color:green;
        """)
        main_layout.addWidget(self.task_create_time)

        # 截止时间
        self.task_deadline = QLabel(f'截止时间：{self.task_data.get("deadline","未提取数据")}')
        self.task_deadline.setObjectName("ordinary_item_label")
        self.task_deadline.setStyleSheet(f"""
            color:red;
        """)
        main_layout.addWidget(self.task_deadline)

        # 剩余时间
        create_time = self.task_data.get("create_time",0)
        deadline_time = self.task_data.get("deadline",0)
        remaining_time = CalculatorMath.tr_timer(CalculatorMath.math_remaining(deadline_time))

        if remaining_time.get("time_type","未找到") == "未超时":
            self.task_remaining = QLabel(f'剩余进行中：{remaining_time.get("parts_str","未找到")}')
            self.task_remaining.setObjectName("ordinary_item_label")
            self.task_remaining.setStyleSheet(f"""
                color:#{DataMap.UrgencyLevelColor.get(urgency_index,"#000")};
            """)
            main_layout.addWidget(self.task_remaining)
        else:
            self.task_remaining = QLabel(f'计时已超时：{remaining_time.get("parts_str","未找到")}')
            self.task_remaining.setObjectName("ordinary_item_label")
            self.task_remaining.setStyleSheet(f"""
                color:#{DataMap.UrgencyLevelColor.get(urgency_index,"#000")};
            """)
            main_layout.addWidget(self.task_remaining)

        progress_container_layout = QHBoxLayout()

        percentage_time = CalculatorMath.calculate_time_percentage(create_time, deadline_time)
        # QProgressBar ：设置背景为浅灰色
        # QProgressBar::chunk: 设置进度条为深绿色
        self.progress_bar = QProgressBar()

        # 设置文本格式，只会显示百分比数值
        self.progress_bar.setFormat('%p%')

        self.progress_bar.setStyleSheet(f"""
            QProgressBar{{
                font-family: 微软雅黑;
                border:none;
                background-color:#80{DataMap.UrgencyLevelColor.get(urgency_index,"#000")};
                height:8px;
                border-radius:8px;
                text-align:center;
                font-size:8pt;
                font-weight:bold;
                color:#000;
            }}
            QProgressBar::chunk{{
                background-color:#{DataMap.UrgencyLevelColor.get(urgency_index,"#000")};
                border-radius:8px;
                
                margin:0;
            }}
            QProgressBar::chunk:selected{{
                color:white;
            }}
        """)
        self.progress_bar.setValue(round(percentage_time))

        # 添加到新的水平布局
        progress_container_layout.addWidget(self.progress_bar)

        # 水平布局添加到垂直布局
        main_layout.addLayout(progress_container_layout)

        # 放入主布局
        main_container_layout.addLayout(main_layout)
        self.setLayout(main_container_layout)

    def sizeHint(self):
        return QSize(0,PcConfig.TASK_ITEM_HEIGHT)