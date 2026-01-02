from datetime import datetime, timedelta


class CalculatorMath:
    def __init__(self):
        pass


    # 计算剩余时间 工具函数->人类不适于读
    @staticmethod
    def math_remaining(deadline_time):

        # 转换模版
        time_format = "%Y-%m-%d %H:%M:%S"

        try:
            # 将字符串转换为 datetime对象
            deadline = datetime.strptime(deadline_time,time_format)
            current_time = datetime.now()
            remaining = deadline - current_time
            return remaining



        except (ValueError,TypeError):
            return "时间格式错误"


    # 转换为人类可读的内容
    @staticmethod
    def tr_timer(remaining_time):
        time_type = "未超时"
        """
            :return 人类可读时间
        """
        if not isinstance(remaining_time,timedelta):
            return str(remaining_time)

        if remaining_time.total_seconds() < 0:
            time_type = "已超时"

        days = remaining_time.days

        # 提取秒
        total_seconds = remaining_time.seconds
        # 转换小时和分钟
        hours = total_seconds // 3600
        minutes = (total_seconds - hours * 3600) // 60
        seconds = total_seconds - hours * 3600 - minutes * 60

        # 构建结果字符串
        parts = f"{abs(days)}天-{hours}小时-{minutes}分钟-{seconds}秒"

        return {
            "time_type": time_type,
            "parts_str": parts
        }


    # 计算创建时间于截止时间中的百分率
    @staticmethod
    def calculate_time_percentage(create_timer_str,deadline_time_str):
        time_format = "%Y-%m-%d %H:%M:%S"

        try:
            # 转换为 datetime 对象
            create_timer = datetime.strptime(create_timer_str,time_format)
            deadline_time = datetime.strptime(deadline_time_str,time_format)

            # 获取当前时间
            current_time = datetime.now()

            # 计算总时长和已用时长
            total_duration = deadline_time - create_timer
            elapsed_time = current_time - create_timer

            # 截止时间在创建时间之前 -> 超时
            if total_duration.total_seconds() <= 0:
                return 100.0

            # 当前时间还没到创建时间 -> 未计算
            if elapsed_time.total_seconds() <= 0:
                return 0.0

            # 当前的时间超出截止时间
            if current_time > deadline_time:
                return 100.0

            percentage = (elapsed_time.total_seconds() / total_duration.total_seconds()) * 100
            return round(percentage,1)



        except ValueError:
            print(f"错误：时间格式不正确。请使用'{time_format}'格式")
            return None

    @staticmethod
    def calculator_num(num,percentage):
        """
        聚酸一个数的百分之几是多少
        :param num: 原始数据
        :param percentage: 百分率
        :return: 计算的数据
        """
        if percentage == 0:
            return 0

        return round(num * (percentage / 100))



    @staticmethod
    def tr_time_date(str):
        time_format = "%Y-%m-%d %H:%M:%S"
        return datetime.strptime(str,time_format)