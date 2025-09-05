class LocateException(Exception):
    """自定义异常，统一各种定位错误"""
    def __init__(self, message):
        if 'Stacktrace' in message:
            message = message[message.index('Message:') + len('Message: '):message.index('Stacktrace')]
        self.message = message.strip()

    def __str__(self):
        return f"出错: {self.message}"

if __name__=='__main__':
    print(LocateException('这是一种错误'))
    print(LocateException('Message: 这是另一种错误，做个实验 Stacktrace后面一大推错误信息'))