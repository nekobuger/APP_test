import unittest
from time import sleep
from ddt import ddt, data, unpack
from common.AppHTMLTestRunner import HTMLTestRunner
from common.casebase import BaseTestCase
from common.casedata import read_casedata
from locators.mumu_calc import calc_act

cases=read_casedata('calc.xlsx', dtype={'数1':str, '数2':str, '预期结果':str})
# cases=[cases[1]]
# print(cases)
@ddt
class Calc(BaseTestCase):
    @data(*cases)
    @unpack
    def test_calc(self, case_info, num1, sign, num2, oper, expect, _): #_接收不用的数据
        # if '01' in case_info:
        #     self.click(calc_act, '同意', wait_seconds=3)
        for i in num1:
            sleep(1)
            self.click(calc_act, '0-9', i)
        self.click(calc_act, sign)
        for i in num2:
            sleep(1)
            self.click(calc_act, '0-9', i)
        self.click(calc_act, oper)
        sleep(1)
        actual=self.get_text(calc_act, 'result')
        self.check_equal(case_info, '计算器', str(actual), expect)
        self.raise_bugs()
if __name__=='__main__': #右击不生成报告
    # unittest.main(verbosity=2)
    loader = unittest.defaultTestLoader
    suite = loader.discover('../testcase', 'test_geny_calc.py')
    report_file = open('../report/calc.html', 'wb')
    runner = HTMLTestRunner(report_file, title='计算器功能测试报告', description='报告环境描述', verbosity=2)
    runner.run(suite)