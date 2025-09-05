## 永久修改pip安装源
* 在cmd下执行命令(此命令仅需在计算机中输入一次，自动适用于所有项目)
  * pip config set global.index-url https:\/\/pypi.doubanio.com/simple
* 验证是否修改成功
  * pip config list
## 使用虚拟环境
* pycharm解释器选择Virtualenv
* 右击项目中.venv下的Scripts→打开于终端，输入命令activate激活(即启用或进入)虚拟环境
* 输入命令安装相关包
  * pip install pyyaml pandas openpyxl pillow pywin32 pywinauto Appium-Python-Client ddt pyperclip
## 线性代码testcase/linear_calc.py：
* 三个目的：拿到元素的定位方式、拿到业务流程、方便发现和解决错误
* 真正测试时不使用这个代码，甚至都可以不写这个代码，线性代码不属于框架的一部分
## 框架
* 框架是由包、模块、类和方法、函数构成的一个整体，是可以复用的代码体，供一个团队共同使用，可以用于所有软件的测试，使用者可以根据实际需要增删改代码。框架中的包名、模块名、类名、方法名、函数名等都由团队约定好，除非必需，以后不能再修改
* 1、数据文件
  * (1) 测试环境和设备信息存入device/appinfo.py：需要改此文件中设备类型__mobile_type__的值，根据需要添加设备的所需能力(或环境信息)
  * (2) 用例数据存入data/*.xlsx：测试时需要上传相关文件
    * data中只存放用例数据文件，其他无关内容不要放到这里
    * excel文件中的列名由团队约定好，不能随便改
    * 一般一个功能或一个网页对应一个excel用例数据文件
  * (3) drivers/*driver.exe：存放测试混合app和webapp时需要的驱动器
  * (4) 元素定位locators/*.py：修改或增加定位方式
    * locators中只存放写有定位方式代码的文件，其他无关内容不要放到这里
    * 一般一个页面窗口中所有元素的定位方式对应一个py文件中的一个字典，py文件名由测试人员自己定义，存储定位的方式是使用字典还是其他方式可以由团队约定
  * (5) log目录：用于存放程序自动生成的日志文件，不要删除log目录，不要主动往这个目录中放其他任何内容
  * (6) report目录：用于存放程序自动生成的测试报告文件，不要删除report目录，不要主动往这个目录中放其他任何内容
  * (7) screenshots目录：用于存放程序自动生成的截图文件，不要删除screenshots目录，不要主动往这个目录中放其他任何内容
  * (8) logconf.ini：日志配置文件
    * 这个文件位置不能动，只能修改第9行的日志级别和第45行的日志文件名，其他内容不要修改
* 2、公用代码common包
  * (1) 日志处理log.py
    * log()：用于在每个函数和每个类的方法中打印日志到控制台以及日志文件
  * (2) 读取并处理用例数据函数casedata.py
    * read_casedata(xlsfile, columns=None, dtype=None)：用于读用例数据文件xlsfile中columns指定的多列数据，可以指定某些列的数据类型dtype，返回二维用例列表\[\[用例信息, 页面地址, 页面字段多个列, 预期结果多个列, 数据库预期行数\]\]，注意：处理完的用例中已经不存在用例编号列和用例标题列，这两列已合并为一个新列叫用例信息
  * (3) 自定义异常exception.py
    * LocateException(Exception)：简化异常信息，主要用于元素定位代码中
  * (4) 页面操作page.py：测试时根据需要修改此文件，原有代码不能删除，可以注释
    * screenshot()：比对失败截图，用于发现缺陷时截图
    * Page：操作类
      * \_\_keep_monitor_top()：模拟器置顶，不适用于真机
      * start_driver()：启动驱动器，置顶模拟器(不适用于真机)
      * open_app()：打开app
      * close_app()：关闭app
      * quit_driver()：退出驱动器，最小化模拟器(不适用于真机)
      * __find_element(locator=None, condition='visibility', wait_seconds=None)：内部函数，禁止类外调用，实现appium直接定位、显式等待元素出现定位，定位到元素时返回元素，未定位到元素时返回异常信息
      * __find_elements(locator=None, condition='visibility', wait_seconds=None)：内部函数，禁止类外调用，实现appium直接定位、显式等待元素出现定位所有指定的元素，定位到元素时返回元素列表，未定位到元素时返回异常信息
      * __simulate_get_text(e)：内部函数，禁止类外调用，模拟按键ctrl a全选，ctrl c复制到剪切板，返回值元素中的文本或空值
      * __simulate_clear(e)：内部函数，禁止类外调用，模拟按键清除元素内容，使用循环清空是因一次清空可能会导致网页元素如div直接被清除
      * clear(page_dict, field, simulate_key=False, wait_seconds=None)：清除页面page_dict中field字段如文本框/密码框/多行文本框中的文字
      * input(page_dict, field, text=None, simulate_key=False, wait_seconds=None)：在页面page_dict中field字段如文本框/密码框/多行文本框中输入文字text
      * click(page_dict, fields, indexes_values_texts=None, simulate_finger=None, wait_seconds=None)：单击单选按钮/命令按钮/链接/复选框/下拉列表/文本
      * get_text(page_dict=None, field=None, is_alert=False, simulate_key=False, wait_seconds=None)：获得任意元素中的文本
      * get_attribute(page_dict, field, attribute, wait_seconds=None)：获得属性值
      * scroll_up(duration=200)：滚动整个窗口到屏幕顶端，从屏幕中间偏上位置滑动到中间偏下位置
      * scroll_down(duration=200)：滚动整个窗口到屏幕底部，从屏幕中间偏下位置滑动到中间偏上位置
      * scroll_to_element(page_dict, field, wait_seconds=None)：滚动窗口到元素处 
  * (5) 用例基类casebase.py
    * BaseTestCase(unittest.TestCase, Page)：自动化测试用例基类
      * setUpClass()：所有用例前执行的代码，重写unittest.TestCase的同名方法，方法名不能改变
      * setUp()：每条用例前执行的代码，重写unittest.TestCase的同名方法，方法名不能改变
      * tearDown()：每条用例后都执行的代码，重写unittest.TestCase的同名方法，方法名不能改变
      * tearDownClass()：所有用例后执行的代码，重写unittest.TestCase的同名方法，方法名不能改变
      * check_in(case_info, which_page, actual, expect)：检查实际结果是否包含预期，使用in断言
      * check_equal(case_info, which_page, actual, expect)：检查实际结果是否等于预期，使用==断言
      * check_alert(case_info, which_alert, alert_expect=None)：弹窗断言，app中不常用
      * raise_bugs()：真的的断言，断言失败时，抛出断言失败异常
  * (6) 生成测试报告AppHTMLTestRunner.py：可以改文件名，不能改此文件中的代码
* 3、自动化用例testcase包
  * 内部存放测试多个页面的py文件，一般一个页面编写一个py文件
  * 测试时主要新建、编写和修改这里的文件以及代码
  * \*.py：内部存放测试代码，py文件名由测试人员自定义
    * 自定义类名(BaseTestCase)：自动化测试用例类，类名由测试人员自定义
      * test_*()：自动化测试方法，方法名由测试人员自定义，但必须test开头，内部按照业务流程调用前面的方法和函数写代码
  * 通常本次想执行testcase包中的哪些py文件中的测试用例，就把要测试的py文件名中加上test单词，本次不测试的去掉test单词
* 4、运行测试runtest包
  * run.py：用于执行任意多个自动化测试用例，测试时根据需要修改此文件
  * loader.discover('../testcase', '\*test\*.py')中的test根据实际情况修改
  * report_name='../report/webcalc.html'中的webcalc根据实际情况修改
  * HTMLTestRunner(report_file, title='calc功能测试报告', description='报告环境描述', verbosity=2)中的测试报告标题title和描述description根据实际情况修改
## 使用框架的你需要做什么
1. 修改logconf.ini中第44行的日志文件名
2. 修改device/appinfo.py中的__mobile_type__以及设备信息和app信息
3. 上传正确版本的浏览器驱动器到drivers目录(NativeApp不需要)
4. 上传用例数据文件到data目录中
5. 在locators目录中新建或修改页面定位方式
6. 在testcase包中编写自动化测试用例代码，一个网页创建一个py文件
7. 在runtest包中的run.py中修改代码，批量执行多个网页的自动化测试用例