from time import sleep
from appium import webdriver
from appium.options.common import AppiumOptions
from selenium.webdriver.common.by import By
from common.casedata import read_casedata
from locators.mumu_calc import calc_act
device={
    "__name__": "模拟器",
    "platformName": "Android",
    "platformVersion": "12",
    "appPackage": "com.xiaoxiu.calculatorandroid",
    "appActivity": ".page.MainActivity",
    "automationName": "uiautomator2",
    "noReset": True,
}
opts = AppiumOptions()
opts.load_capabilities(device)
driver = webdriver.Remote("http://localhost:4723", options=opts)
cases=read_casedata('calc.xlsx', ['用例编号', '用例标题', '数1', '运算符', '数2', '运算操作', '预期结果'], dtype={'数1':str, '数2':str, '预期结果':str})
for case in cases:
    driver.activate_app(device['appPackage'])
    sleep(2)
    case_info, n1, si, n2, op, exp=case
    for i in n1:
        driver.find_element(calc_act['0-9'][0], calc_act['0-9'][1]%i).click()
    driver.find_element(*calc_act[si]).click()
    for i in n2:
        driver.find_element(calc_act['0-9'][0], calc_act['0-9'][1]%i).click()
    driver.find_element(*calc_act[op]).click()
    sleep(3)
    shiji=driver.find_element(By.ID, 'inputlabel').text
    print(shiji, shiji==exp)
    driver.terminate_app(device['appPackage'])
sleep(5)
driver.quit()