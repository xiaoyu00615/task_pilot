import re

from pygments.lexer import default


class PublicUtils:

    # 提取字符串中的数字
    @staticmethod
    def extract_integers(text):
        if text is None:
            return 0

        text_str = str(text).strip()

        numbers = re.findall(r'\d+',text_str)
        return int(numbers[0]) if numbers else 0