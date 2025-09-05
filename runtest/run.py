import unittest
from common.AppHTMLTestRunner import HTMLTestRunner
# import time
loader=unittest.defaultTestLoader
suite=loader.discover('../testcase', '*test*.py')
# runner=unittest.TextTestRunner(verbosity=2)
# report_name=f"../report/{time.strftime('%Y%m%d_%H%M%S')}.html"
report_name='../report/calc.html'
report_file=open(report_name, 'wb')
runner=HTMLTestRunner(report_file, title='计算器功能测试报告', description='报告环境描述', verbosity=2)
runner.run(suite)