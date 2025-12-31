import re

class PublicUtils:

    # 提取字符串中的数字
    @staticmethod
    def extract_integers(text):
        numbers = re.findall(r'\d+',text)
        if len(numbers) == 1:
            return numbers[0]

        return 999