from PyQt5.QtCore import pyqtSignal, QSize, Qt
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QSizePolicy, QProgressBar, QHBoxLayout, QPushButton
from utils.calculate_math import CalculatorMath
from config.pc_config import PcConfig
from utils.public import PublicUtils
from map.data_map import DataMap

class TaskItemUi(QWidget):
    # 定义信号,传递整数参数-> id
    task_completed = pyqtSignal(int)
    task_deleted = pyqtSignal(int)

    def __init__(self,task_data:dict,parent=None,column_index:int=-1):
        super().__init__(parent)
        self.task_data = task_data
        self.task_id = task_data.get("id",0)
        self.column_index = column_index
        self._init_ui()

        self.update_display(task_data)

    def _init_ui(self):
        # 计算紧急度索引
        urgency_level = self.task_data.get("urgency", "未提取数据")

        urgency_index = f"{PublicUtils.extract_integers(urgency_level)}"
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
        self.task_name = QLabel(f'{self.column_index}、{self.task_data.get("task_name", "未命名")}')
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

        self.task_urgency = QLabel(f'紧急度：{DataMap.UrgencyLevelObj.get(urgency_level,"未找到")}')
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

        # 所有任务信息之后添加一个伸缩项
        main_layout.addStretch()
        # 水平布局
        button_layout = QHBoxLayout()
        button_layout.setContentsMargins(5,5,5,5)
        button_layout.setSpacing(5)

        button_layout.addStretch()


        self.complete_btn = QPushButton("已完成")
        self.delete_btn = QPushButton("删除")

        # 设置按钮固定宽度
        self.complete_btn.setFixedWidth(60)
        self.delete_btn.setFixedWidth(60)

        # 给按钮添加样式
        self.complete_btn.setObjectName("complete_btn_style")
        self.delete_btn.setObjectName("delete_btn_style")

        self.complete_btn.setCursor(Qt.PointingHandCursor)
        self.delete_btn.setCursor(Qt.PointingHandCursor)

        # 将按钮的点击事件链接到信号发射函数
        self.complete_btn.clicked.connect(self._emit_complete_signal)
        self.delete_btn.clicked.connect(self._emit_delete_signal)

        button_layout.addWidget(self.complete_btn)
        button_layout.addWidget(self.delete_btn)


        main_layout.addLayout(button_layout)
        main_container_layout.addLayout(main_layout)
        # 放入主布局
        self.setLayout(main_container_layout)


    def update_display(self,new_task_data:dict):
        """
        根据新的数据更新UI显示，但不重建控件
        :param new_task_data:
        :return:
        """
        # 更新内部数据副本
        self.task_data = new_task_data

        # === 只会更新变化的部分 ===

        # 1.更新剩余时间
        remaining_time = CalculatorMath.tr_timer(CalculatorMath.math_remaining(new_task_data.get('deadline',0)))
        if remaining_time.get('timer_type',"未找到") == "未超时":
            self.task_remaining.setText(f'剩余进行中:{remaining_time.get("parts_str","未找到")}')
        else:
            self.task_remaining.setText(f"计时已超时:{remaining_time.get("parts_str","未找到")}")

        # 更新进度条
        create_time = new_task_data.get('create_time',0)
        deadline_time = new_task_data.get('deadline',0)
        percentage_time = CalculatorMath.calculate_time_percentage(create_time,deadline_time)
        self.progress_bar.setValue(round(percentage_time))








    def sizeHint(self):
        return QSize(0,PcConfig.TASK_ITEM_HEIGHT)


    def _emit_complete_signal(self):
        # 附带任务id
        self.task_completed.emit(self.task_id)

    def _emit_delete_signal(self):
        # 删除按钮
        self.task_deleted.emit(self.task_id)


    def update_column_index(self,new_index:int):
        """同步列内显示序号"""
        self.column_index = new_index
        self.task_name.setText(f"{self.column_index}、{self.task_data.get("task_name","未命名")}")