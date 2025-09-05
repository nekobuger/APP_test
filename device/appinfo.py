import os
project_path=os.path.dirname(os.path.dirname(__file__))
environment={
    "__mobile_type__": "模拟器", #设备类型，值可以写模拟器、真机
    # "deviceName": "127.0.0.1:7555", #只有一台设备参与测试时可不写
    "platformName": "Android",
    "platformVersion": "12",
    "appPackage": "com.xiaoxiu.calculatorandroid",
    "appActivity": ".page.MainActivity",
    "automationName": "uiautomator2",
    "noReset": True,
    # "chromedriverExecutable": "E:\\1Software Testing\\09Appium\\unit_apptest\\drivers\\chromedriver_v74.exe", #测试混合app或webapp才写
} #设备环境