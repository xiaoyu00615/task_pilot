
class PcConfig:
    MAIN_WINDOW_WIDTH = 1280
    MAIN_WINDOW_HEIGHT = 600

    TASK_ITEM_HEIGHT = 270

    # 刷新时间
    REFRESH_TIME = 1000



class UrgencyTimeMap:
    LEVEL_1_MAX = 12 * 60 * 60  # 12小时
    LEVEL_2_MAX = 36 * 60 * 60  # 36小时
    LEVEL_3_MAX = 72 * 60 * 60  # 72小时
    LEVEL_4_MAX = 120 * 60 * 60 # 120小时
    LEVEL_5_MAX = 168 * 60 * 60 # 168小时
    LEVEL_6_MAX = 336 * 60 * 60 # 336小时
    LEVEL_7_MAX = 504 * 60 * 60 # 504小时
    LEVEL_8_MAX = 672 * 60 * 60 # 672小时
    LEVEL_9_MAX = 720 * 60 * 60 # 720小时
    LEVEL_10_MAX = 720 * 60 * 60# 720小时以上


class PriorityConfig:
    MIN_URGENCY_LEVEL = 1
    MAX_URGENCY_LEVEL = 10

    # 四象限判断阈值
    QUADRANT_IMPORTANT_THRESHOLD = 5
    QUADRANT_URGENCY_THRESHOLD = 5






























