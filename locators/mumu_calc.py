from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.common.by import By

calc_act={
    '__name__': '极简计算器', #自定义元数据(用于解释描述数据等)如网页名字
    "同意": ('-android uiautomator', 'text("同意")'),
    '0-9': ('-android uiautomator', 'text("%s")'),
    '.': ('-android uiautomator', 'text(".")'),
    '=': ('id', 'btnDeng'),
    'C': ('id', 'btnC'),
    '÷': ('id', 'btnChu'),
    '×': ('id', 'btnChen2'),
    '-': ('id', 'btnJian'),
    '+': ('id', 'btnJia'),
    'result': (By.ID, 'inputlabel')
}