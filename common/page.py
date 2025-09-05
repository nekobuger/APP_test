import logging, subprocess, pyperclip, warnings
from datetime import datetime
from time import sleep, strftime
from appium import webdriver
from appium.options.common import AppiumOptions
from pywinauto import Application, Desktop
from selenium.common import WebDriverException, NoSuchElementException, TimeoutException, InvalidSelectorException, UnexpectedAlertPresentException, ElementNotInteractableException, InvalidElementStateException
from selenium.webdriver import ActionChains, Keys
from selenium.webdriver.support import expected_conditions
from selenium.webdriver.support.wait import WebDriverWait
from urllib3.exceptions import MaxRetryError
from common.exception import LocateException
from common.log import log
from device.appinfo import environment


def screenshot():
    """比对失败截图，自动调用，无需主动调用，截图保存为：项目/screenshots/日期_时间_毫秒.png"""
    try:
        now = datetime.now()
        milliseconds = now.microsecond // 1000 #除以1000得到毫秒
        now_time = strftime("%Y%m%d_%H%M%S") + f'_{milliseconds:03d}' #年月日_时分秒_毫秒
        filename = f'../screenshots/{now_time}.png' #不能使用绝对路径，绝对路径的图片在网页中无法显示
        with open(filename, "wb") as f:
            subprocess.run(f"adb exec-out screencap -p", stdout=f, check=True)
        log().warning(f'截图文件已保存到{filename}') #截图以日志方式写入报告
        return filename
    except Exception as e:
        log().error(f'截图出错：{type(e)} {e}')
        exit()
        
class Page:
    @classmethod
    def __keep_monitor_top(cls):
        """
        功能：模拟器置顶，不适用于真机
        各常用模拟器窗口标题：
            木木：MuMu安卓设备
            genymotion：Custom
            雷电：雷电模拟器
        注意：测试时，不要同时开多个设备(含模拟器和真机)
        """
        try:
            warnings.simplefilter('ignore', UserWarning) #忽略pywinauto需要python32版本警告
            windows=Desktop().windows() #获取所有顶层窗口
            needed_windows=[]
            for title in ['MuMu安卓设备', 'Custom', '雷电模拟器', '夜神', '逍遥']: #其他模拟器自己补充
                for win in windows:
                    if title.lower() in win.window_text().lower(): #寻找指定标题的窗口
                        needed_windows.append(win)
            if len(needed_windows) == 1:
                title=needed_windows[0].window_text()
                mobile_type='木木' if 'mumu' in title.lower() else ('Genymotion' if 'genymotion' in title.lower() else ('雷电' if 'Custom' in title.lower() else ('夜神' if '夜神' in title.lower() else '真机')))
                app = Application().connect(title=title) #连接指定窗口程序
                cls.__window=app.window(title=title) #切换到指定窗口
                cls.__window.set_focus() #窗口获得焦点(置顶)
                log().info(f'{mobile_type}模拟器置顶运行')
            elif len(needed_windows) ==0:
                log().error(f'未找到指定的模拟器窗口，请检查模拟器是否已启动、指定的窗口标题是否正确')
                exit()
            else:
                log().error(f'模拟器窗口超过一个')
                exit()
        except Exception as e:
            log().error(f'模拟器未启动或启动出错：{type(e)} {e}')
            exit()

    @classmethod
    def start_driver(cls):
        """启动驱动器，置顶模拟器，真机不能置顶"""
        try:
            if environment['__mobile_type__']!='真机':
                cls.__keep_monitor_top() #真机不需要置顶
            app_name=environment['appPackage']
            opts = AppiumOptions()
            opts.load_capabilities(environment)
            logging.getLogger("urllib3").setLevel(logging.ERROR) #禁用appium的日志
            cls.driver=webdriver.Remote("http://localhost:4723", options=opts) #注意第一次启动驱动器时会自动启动app
            log().info(f'启动驱动器和app应用{app_name}')
            sleep(3)
        except WebDriverException as e:
            if 'Could not find a connected Android device' in str(e):
                log().error(f'启动驱动器和app应用出错：adb未连接到设备{environment['deviceName']}')
                exit()
            elif 'Permission Denial' in str(e):
                log().error(f'启动驱动器和app应用出错：请检查设备权限如root权限')
                exit()
            elif "the app doesn't exist" in str(e):
                log().error(f'启动驱动器和app应用出错：app应用{app_name}未安装')
                exit()
            else:
                log().error(f'启动驱动器和app应用出错：{type(e)} {e}')
                exit()
        except MaxRetryError:
            log().error(f'启动驱动器和app应用{app_name}出错：appium没有启动')
            exit()
           #NewConnectionError, WinError, MaxRetryError
        except Exception as e:
            log().error(f'启动驱动器和app应用{app_name}出错：{type(e)} {e}')
            exit()

    def open_app(self):
        """打开app，切换到指定页面"""
        app_name=environment['appPackage']
        app_page=environment['appActivity']
        try:
            if self.driver.query_app_state(app_name)!=4:
                self.driver.activate_app(app_name) #app启动或置于前台
                self.driver.wait_activity(app_page, timeout=3) #切换到指定页面
            log().info(f'启动app应用{app_name}，进入{app_page}页面')
            sleep(1)
        except Exception as e:
            log().error(f'启动app应用{app_name}出错：{e}')

    def close_app(self):
        """关闭app"""
        app_name=environment['appPackage']
        try:
            sleep(1)
            self.driver.terminate_app(app_name)
            log().info(f'关闭app应用{app_name}')
        except Exception as e:
            log().error(f'关闭app出错：{e}')

    @classmethod
    def quit_driver(cls):
        """退出驱动器，最小化模拟器，真机不能最小化"""
        try:
            sleep(3)
            cls.driver.quit()
            if environment['__mobile_type__']!='真机':
                cls.__window.minimize()
            log().info('退出驱动器')
        except Exception as e:
            log().error(f'退出驱动器出错：{e}')

    def __find_element(self, locator=None, condition='visibility', wait_seconds=None):
        """
        功能：实现appium直接定位、显式等待元素出现定位
        参数：
            locator：定位器元组，定位弹窗时不能为此参数提供实参
            condition：等待条件，默认元素出现参数值visibility，还支持presence、clickable以及等待弹窗出现的参数值alert
            wait_seconds：表示直接定位还是等待出现定位，默认不等待即appium直接定位。轮询时长默认0.5s，如需要可自行添加形参poll_frequency=0.5
        返回值：定位到元素时返回元素，未定位到元素时返回异常信息LocateException
        说明：定位不打印日志，后续实际操作的方法打印日志
        """
        try:
            if wait_seconds:
                if condition == 'visibility':
                    e = WebDriverWait(self.driver, wait_seconds).until(expected_conditions.visibility_of_element_located(locator))
                elif condition == 'presence':
                    e = WebDriverWait(self.driver, wait_seconds).until(expected_conditions.presence_of_element_located(locator))
                elif condition == 'clickable':
                    e = WebDriverWait(self.driver, wait_seconds).until(expected_conditions.element_to_be_clickable(locator))
                elif condition == 'alert':
                    e = WebDriverWait(self.driver, wait_seconds).until(expected_conditions.alert_is_present())
                else:
                    e = LocateException(f'显式等待条件{condition}暂无代码，请自行补充')
            else:
                e = self.driver.find_element(*locator)
            return e #定位到返回元素或LocateException，未定位到抛异常NoSuchElementException或TimeoutException
        except NoSuchElementException: #未定位到元素
            return LocateException(
                f'{locator if locator else ""}未定位到{"弹窗" if condition == "alert" else "元素"}，可增加等待时间或改变定位方式')
        except TimeoutException: #等待未定位到元素
            return LocateException(
                f'{locator if locator else ""}未定位到{"弹窗" if condition == "alert" else "元素"}，可增加等待时间或改变定位方式')
        except InvalidSelectorException: #语法错误
            return LocateException(f'未定位到元素，定位表达式{locator}语法错误')
        except UnexpectedAlertPresentException: #非预期弹窗
            return LocateException(f'{locator}未定位到元素，出现非预期弹窗')
        except Exception as ex: #其他错误
            ee = str(ex)
            if 'Stacktrace' in ee:
                ee = ee[ee.index('Message:') + len('Message: '):ee.index('Stacktrace')]
            return LocateException(f'{type(ex)} {ee}')

    def __find_elements(self, locator=None, condition='visibility', wait_seconds=None):
        """
        功能：实现appium直接定位、显式等待元素出现定位所有指定的元素
        参数：
            locator：定位器元组，定位弹窗时不能为此参数提供实参
            condition：等待条件，默认元素出现参数值visibility，还支持presence、clickable，不支持alert
            wait_seconds：表示直接定位还是等待出现定位，默认不等待即appium直接定位。轮询时长默认0.5s，如需要可自行添加形参poll_frequency=0.5
        返回值：定位到元素时返回元素列表，未定位到元素时返回异常信息(LocateException、Exception)
        """
        try:
            if wait_seconds:
                if condition == 'visibility':
                    e = WebDriverWait(self.driver, wait_seconds).until(expected_conditions.visibility_of_element_located(locator))
                elif condition == 'presence':
                    e = WebDriverWait(self.driver, wait_seconds).until(expected_conditions.presence_of_element_located(locator))
                elif condition == 'clickable':
                    e = WebDriverWait(self.driver, wait_seconds).until(expected_conditions.element_to_be_clickable(locator))
                else:
                    e = LocateException(f'显式等待条件{condition}暂无代码，请自行补充')
            else:
                e = self.driver.find_elements(*locator)
            return e #定位到返回元素列表或LocateException，未定位到抛异常NoSuchElementException或TimeoutException
        except NoSuchElementException: #未定位到元素
            return LocateException(f'{locator if locator else ""}未定位到元素，可增加等待时间、或改变定位方式')
        except TimeoutException: #等待未定位到元素
            return LocateException(f'{locator if locator else ""}未定位到元素，可增加等待时间、或改变定位方式')
        except InvalidSelectorException: #语法错误
            return LocateException(f'未定位到元素，定位表达式{locator}语法错误')
        except UnexpectedAlertPresentException: #非预期弹窗
            return LocateException(f'{locator}未定位到元素，出现非预期弹窗')
        except Exception as ex: #其他错误
            ee = str(ex)
            if 'Stacktrace' in ee:
                ee = ee[ee.index('Message:') + len('Message: '):ee.index('Stacktrace')]
            return LocateException(f'{type(ex)} {ee}')

    def __simulate_get_text(self, e):
        """
        功能：模拟按键ctrl a全选，ctrl c复制到剪切板，各操作不要合并到一起，分开写更稳定
        参数：e表示已经定位到的元素
        返回值：元素中的文本
        注意：模拟按键时，务必不要人工操作鼠标和按键
        """
        pyperclip.copy("") #清空剪切板
        actions=ActionChains(self.driver).w3c_actions
        actions.key_action.key_down(Keys.CONTROL).key_down('a').key_up('a').key_up(Keys.CONTROL)
        actions.key_action.key_down(Keys.CONTROL).key_down('c').key_up('c').key_up(Keys.CONTROL)
        actions.perform()
        text=pyperclip.paste().strip() #复制到剪切板
        text=text or e.get_attribute('hint')
        return text

    def __simulate_clear(self, e):
        """
        功能：模拟按键清除元素内容，使用循环清空是因一次清空可能会导致网页元素如div直接被清除
        参数：e表示已经定位到的元素
        注意：模拟按键时，务必不要人工操作鼠标和按键
        """
        text=self.__simulate_get_text(e)
        actions = ActionChains(self.driver).w3c_actions
        for i in range(len(text.strip())):
            # actions.key_action.key_down(Keys.BACKSPACE).pause(300).key_up(Keys.BACKSPACE) #报错无法实现
            actions.key_action.send_keys(Keys.BACKSPACE)
        actions.perform()

    def clear(self, page_dict, field, simulate_key=False, wait_seconds=None):
        """
        功能：清除页面page_dict中field字段如文本框/密码框/多行文本框中的文字
        参数：
            page_dict：网页字典名
            field：网页中的元素字段名
            simulate_key：模拟按键操作，True表示模拟，默认不模拟
            wait_seconds：显式等待的秒数
        """
        try:
            msg = ('模拟按键' if simulate_key else ('appium'+(f'等待{wait_seconds}秒后' if wait_seconds else '')))+f'''清空"{page_dict['__name__']}"页面中的"{field}"'''
            locator=page_dict[field]
            e=self.__find_element(locator, wait_seconds=wait_seconds)
            if type(e)==LocateException: #没定位到
                log().error(f'{msg}{e}')
                exit()
            else: #appium定位到元素
                if simulate_key: #模拟按键操作
                    self.__simulate_clear(e)
                else:
                    e.clear()
                log().info(msg)
        except (ElementNotInteractableException, InvalidElementStateException): #appium可以定位但不能清空(提示不能交互、无效元素状态)
            log().error(f'{msg}出错：{locator}定位的元素不能交互，可增加等待时间、改变定位方式或模拟按键清空')
            exit()
        except KeyError:
            log().error(f'{msg}出错：字段名{field}不存在')
            exit()
        except Exception as ex:
            ee=str(ex)
            if 'Stacktrace' in ee:
                ee=ee[ee.index('Message:')+len('Message: '):ee.index('Stacktrace')]
            log().error(f'{msg}出错：{type(ex)} {ee}')

    def input(self, page_dict, field, text=None, simulate_key=False, wait_seconds=None):
        """
        功能：在页面page_dict中field字段如文本框/密码框/多行文本框中输入文字text
        参数：
            page_dict：存储定位方式的页面字典
            field：页面待操作的字段名，是页面字典中的键名
            text：待输入的文本
            simulate_key：模拟按键输入，True表示模拟，默认不模拟，通过模拟按键粘贴实现
            wait_seconds：显式等待的秒数，默认不等待
        """
        try:
            msg = ('模拟按键' if simulate_key else 'appium'+(f'等待{wait_seconds}秒后' if wait_seconds else ''))+f'''在"{page_dict['__name__']}"页面的"{field}"中输入"{text}"'''
            locator=page_dict[field]
            e=self.__find_element(locator, wait_seconds=wait_seconds)
            if type(e)==LocateException: #没定位到
                log().error(f'{msg}{e}')
                exit()
            else: #appium定位到了
                if simulate_key: #模拟按键操作
                    if not eval(e.get_attribute('long-clickable').capitalize()): #注意属性值都是字符串类型
                        log().error(f'{msg}出错：此元素不支持复制粘贴')
                        exit()
                    actions=ActionChains(self.driver).w3c_actions
                    actions.pointer_action.move_to(e)
                    # actions.key_action.send_keys(text) #不支持输入汉字
                    self.driver.set_clipboard_text(text) #设置剪切板内容
                    actions.key_action.key_down(Keys.CONTROL).key_down('v').key_up('v').key_up(Keys.CONTROL) #粘贴
                    actions.perform()
                else:
                    e.clear()
                    e.send_keys(text)
                log().info(msg)
        except (ElementNotInteractableException, InvalidElementStateException): #appium可以定位但不能输入文本(提示不能交互)，改用js在页面page_dict中元素field字段中输入文字text
            log().error(f'{msg}出错：{locator}定位的元素不能交互，可增加等待时间、改变定位方式或模拟按键输入文本')
            exit()
        except KeyError:
            log().error(f'{msg}出错：字段名{field}不存在')
            exit()
        except Exception as ex:
            ee=str(ex)
            if 'Stacktrace' in ee:
                ee=ee[ee.index('Message:')+len('Message: '):ee.index('Stacktrace')]
            log().error(f'{msg}出错：{type(ex)} {ee}')

    def click(self, page_dict, fields, indexes_values_texts=None, simulate_finger=None, wait_seconds=None):
        """
        功能：
            单击单选按钮、命令按钮、链接
            单击复选框：支持单击或选择一项，单击或选择多项；只能通过value定位和整数1开始的第几个定位即相同属性定位到的多个复选项可通过谓词索引定位1开始的第几个，不能用双标记的text定位
            单击下拉列表：支持单击或选择一项，单击或选择多项；可以通过value、text、整数1开始的第几个即相同属性定位到的一个或多个下拉列表项可通过谓词索引定位1开始的第几个，不支持index定位
            单击文本：支持单击包含某些下标/value/文本text的元素，定位表达式中多用%s
        参数：
            page_dict：存储定位方式的页面字典
            fields：页面待操作的字段名，是页面字典中的键名，嵌套键的写法如'性别.女'(由直接点击解决)，连续多步操作的写法如'登录→立即登录'、'省→市→县'(由模拟手指点击解决)
            indexes_values_texts：待点击的序号(从1开始)、value值、text文本，可以给一个整数、一个字符串、一个列表
            simulate_finger：模拟手指点击，值为move(表示前面都是移动手指到元素，最后一次点击)、click(表示依次点击)，默认None表示不模拟手指。暂不处理带%s的定位
            wait_seconds：显式等待的秒数，默认不等待
        """
        try:
            msg=(f'模拟手指' if simulate_finger else 'appium'+(f'等待{wait_seconds}秒' if wait_seconds else ''))+f'''点击"{page_dict['__name__']}"页面中的"{fields}"'''
            if '→' in fields: #多步连续的操作，支持模拟手指，不支持%s
                flds = fields.split('→')
                for i in range(len(flds)): #前面只是手指移动到元素上，最后一个点击
                    locator = page_dict[flds[i]]
                    if '%s' in locator[1]:
                        log().error(f'暂不支持多个字段接收多个不定量的变化数据')
                        exit()
                    e = self.__find_element(locator, wait_seconds=wait_seconds)
                    if type(e) == LocateException: #appium没定位到元素
                        log().error(f'{msg}{e}')
                        exit()
                    else: #appium定位到元素
                        if simulate_finger:
                            actions=ActionChains(self.driver).w3c_actions
                            if simulate_finger == 'move':
                                actions.pointer_action.move_to(e)
                            else:
                                actions.pointer_action.click(e)
                            sleep(1)
                            if i == len(flds) - 1:
                                actions.pointer_action.click(e)
                            actions.perform()
                        else:
                            e.click()
                log().info(msg)
            else: #如果有嵌套字段名，传来的键名如'性别.女'，表示点击性别下的女，不是先点性别再点女，没有嵌套则直接点，接受使用%s传参
                keys=fields.split('.')
                locator=page_dict[keys[0]][keys[1]] if len(keys)>1 else page_dict[keys[0]] #形如page['性别']['女']、page['重置']
                if indexes_values_texts and '%s' in locator[1]: #定位表达式包含%s，indexes等不能省略
                    if type(indexes_values_texts) in (str, int): #只有一项时存入列表中
                        indexes_values_texts = [indexes_values_texts]
                    for i in indexes_values_texts:
                        e = self.__find_element((locator[0], locator[1] % i), wait_seconds=wait_seconds)
                        si = f'第{i}项(从1开始)' if type(i) == int else f'项"{i}"'
                        if type(e) == LocateException:
                            log().error(f'{msg}{e}')
                            exit()
                        else: #appium定位到元素
                            if simulate_finger:
                                actions=ActionChains(self.driver).w3c_actions
                                actions.move_to(e).click()
                                actions.perform()
                            else:
                                e.click()
                            log().info(f'{msg.replace("的", "")}下的{si}')
                elif not indexes_values_texts: #未提供indexes_values_texts(不论有无%s，有%s无意义忽略)
                    e = self.__find_element(locator, wait_seconds=wait_seconds)
                    if type(e) == LocateException:
                        log().error(f'{msg}{e}')
                        exit()
                    else:
                        if simulate_finger:
                            actions = ActionChains(self.driver).w3c_actions
                            actions.pointer_action.click(e)
                            actions.perform()
                        else:
                            e.click()
                        log().info(msg)
                else: #提供了不含%s的indexes_values_texts(此情况极少见，暂无代码)
                    ...
        except (ElementNotInteractableException, InvalidElementStateException): #appium可以定位但不能输入文本(提示不能交互)，改用js点击页面page_dict中元素field字段
            log().error(f'{msg}出错：{locator}定位的元素不能交互，可增加等待时间、改变定位方式或模拟手指')
            exit()
        except KeyError:
            log().error(f'{msg}出错：字段名{fields}不存在')
            exit()
        except Exception as ex:
            ee = str(ex)
            if 'Stacktrace' in ee:
                ee = ee[ee.index('Message:') + len('Message: '): ee.index('Stacktrace')]
            log().error(f'{msg}出错：{type(ex)} {ee}')

    def get_text(self, page_dict=None, field=None, is_alert=False, simulate_key=False, wait_seconds=None):
        """
        功能：获得元素中的文本，可以获得单标记value值、双标记text值、浮动文本，模式弹窗文本<alert、confirm、prompt>
        参数：
            page_dict：网页字典名
            field：网页中的元素字段名
            is_alert：是否获得弹窗文本
            simulate_key：模拟按键复制到剪切板，True表示模拟，默认不模拟
            wait_seconds：显式等待的秒数
        说明：如果使用text无法获得所需文本，可以使用get_attribute获得
        注意：对于不支持复制粘贴的文本框无法获取到文本尤其是原始文本
        """
        try:
            if page_dict and field and not is_alert: #提供了页面字典名和字段名
                msg=('模拟按键' if simulate_key else (f'appium等待{wait_seconds}秒后' if wait_seconds else ''))+f'''获取"{page_dict['__name__']}"页面中"{field}"的文本'''
                keys=field.split('.')
                locator=page_dict[keys[0]][keys[1]] if len(keys) > 1 else page_dict[keys[0]]
                e=self.__find_element(locator, wait_seconds=wait_seconds)
                if type(e)==LocateException: #appium没定位到元素
                    log().error(f'{msg}{e}')
                    exit()
                else: #appium定位到元素
                    if simulate_key:
                        if eval(e.get_attribute('long-clickable').capitalize()): #注意属性值都是字符串类型，支持长按，一般就支持复制粘贴，密码框一般禁止复制粘贴
                            text=self.__simulate_get_text(e)
                        else:
                            log().error(f'{msg}出错：元素不支持复制文本')
                            exit()
                    else:
                        text=e.text
                    log_text='为空字符串' if text=='' else (None if text is None else f'为"{text}"')
                    log().info(f'{msg}{log_text}')
                return text
            elif is_alert and not page_dict and not field: #提供了is_alert
                alert=self.__find_element(condition='alert', wait_seconds=3)
                filename=None
                if type(alert)==LocateException:
                    alert_text=None
                else:
                    filename=screenshot()
                    alert_text=alert.text
                    alert.accept()
                return alert_text, filename
            else:
                log().error(f'必须同时提供page_dict和field参数，或在同时不提供page_dict和field参数时提供is_alert参数')
                exit()
        except (ElementNotInteractableException, InvalidElementStateException): #appium可以定位但不能交互，改用js获取文本，暂未遇到实际案例
            log().error(f'{msg}出错：{locator}定位的元素不能交互，可增加等待时间、改变定位方式或模拟按键获取文本')
            exit()
        except KeyError:
            log().error(f'{msg}出错：字段名{field}不存在')
            exit()
        except Exception as ex:
            ee = str(ex)
            if 'Stacktrace' in ee:
                ee = ee[ee.index('Message:') + len('Message: '): ee.index('Stacktrace')]
            log().error(f'{msg}出错：{type(ex)} {ee}')
            exit()

    def get_attribute(self, page_dict, field, attribute, wait_seconds=None):
        """
        功能：获得属性值
        属性值都是字符串类型：hint输入框提示文本(文本框原始文本)、checkable是否可勾选、checked是否已勾选、clickable是否可点击、enabled是否可用/启用/可交互/未置灰、focusable是否可获取焦点、focused是否已获得焦点、long-clickable是否支持长按、scrollable是否可滚动、selected是否被选中、displayed是否可见、password是否为密码输入框、input-type输入框类型(如文本/数字等)、showing-hint是否正在显示提示文本、text-entry-key是否有文本输入键(如软键盘)、max-text-length输入文本的最大长度、content-invalid输入内容是否无效、multiline是否为多行输入框、dismissable是否可被关闭(如弹窗)、drawing-order视图在父容器中的绘制顺序、a11y-important对无障碍服务是否重要、screen-reader-focusable是否可被屏幕阅读器聚焦、a11y-focused是否被无障碍服务聚焦、live-region内容动态变化时是否通知无障碍服务、context-clickable是否支持上下文点击（如右键）、heading是否作为标题（无障碍层级）
        参数：
            page_dict：网页字典名
            field：网页中的元素字段名
            attribute：元素属性名
            wait_seconds：显式等待的秒数
        返回值：元素某个属性的值
        """
        try:
            msg=f'''获取"{page_dict['__name__']}"页面中"{field}"的属性'''
            keys=field.split('.')
            locator=page_dict[keys[0]][keys[1]] if len(keys) > 1 else page_dict[keys[0]]
            e=self.__find_element(locator, wait_seconds=wait_seconds)
            if type(e)==LocateException: #appium没定位到元素
                log().error(f'{msg}{e}')
                exit()
            else: #appium定位到元素
                attr=e.get_attribute(attribute)
                log().info(f'{msg}{attribute}={attr}')
                return attr
        except KeyError:
            log().error(f'{msg}{attribute}出错：字段名{field}不存在')
            exit()
        except Exception as ex:
            ee = str(ex)
            if 'Stacktrace' in ee:
                ee = ee[ee.index('Message:') + len('Message: '): ee.index('Stacktrace')]
            log().error(f'{msg}出错：{type(ex)} {ee}')
            exit()

    def scroll_up(self, duration=200):
        """滚动整个窗口到屏幕顶端，从屏幕中间偏上位置滑动到中间偏下位置"""
        window_size = self.driver.get_window_size()
        width = window_size['width']
        height = window_size['height']
        start_x = width * 0.5
        start_y = height * 0.2
        end_x = width * 0.5
        end_y = height * 0.8
        self.driver.swipe(start_x, start_y, end_x, end_y, duration)

    def scroll_down(self, duration=200):
        """滚动整个窗口到屏幕底部，从屏幕中间偏下位置滑动到中间偏上位置"""
        window_size = self.driver.get_window_size()
        width = window_size['width']
        height = window_size['height']
        start_x = width * 0.5
        start_y = height * 0.8
        end_x = width * 0.5
        end_y = height * 0.2
        self.driver.swipe(start_x, start_y, end_x, end_y, duration)

    def scroll_to_element(self, page_dict, field, wait_seconds=None):
        """滚动窗口到元素处"""
        try:
            msg = f'滚动页面到页面{page_dict}中字段{field}处'
            locator = page_dict[field]
            while True:
                e = self.__find_element(locator, wait_seconds=wait_seconds)
                if e:
                    actions = ActionChains(self.driver)
                    actions.w3c_actions.pointer_action.move_to(e)
                    actions.perform()
                    log().info(msg)
                    break
                else:
                    window_size = self.driver.get_window_size()
                    width = window_size['width']
                    height = window_size['height']
                    start_x = width * 0.5
                    start_y = height * 0.8
                    end_x = width * 0.5
                    end_y = height * 0.2
                    self.driver.swipe(start_x, start_y, end_x, end_y, 200)
        except KeyError:
            log().error(f'{msg}出错：字段名{field}不存在')
            exit()
        except Exception as ex:
            ee = str(ex)
            if 'Stacktrace' in ee:
                ee = ee[ee.index('Message:') + len('Message: '): ee.index('Stacktrace')]
            log().error(f'{msg}出错：({type(ex)}){ee}')
            exit()

if __name__=='__main__':
    from selenium.webdriver.common.by import By
    p=Page()
    # p._Page__keep_monitor_top()
    p.start_driver()
    p.open_app()
    # wandoujia={'__name__':'豌豆荚', '前搜索框': (By.ID, 'com.wandoujia.phoenix2:id/a7x'), '后搜索框':(By.ID, 'com.wandoujia.phoenix2:id/a7j')}
    # ------------------------------------------------------------------------------------
    # p.get_text(wandoujia, '前搜索框', wait_seconds=5)
    # p.input(wandoujia, '前搜索框', '江山无限', wait_seconds=5) #无法交互
    # p.input(wandoujia, '前搜索框', '江山无限', simulate_key=True, wait_seconds=5) #实际不能粘贴输入
    # p.clear(wandoujia, '前搜索框', wait_seconds=5) #看不出效果，原始文本无法清空
    # ------------------------------------------------------------------------------------
    # p.get_text(wandoujia, '前搜索框', wait_seconds=5)
    # p.click(wandoujia, '前搜索框', wait_seconds=5)
    # p.get_text(wandoujia, '后搜索框', wait_seconds=5)
    # p.input(wandoujia, '后搜索框', '冰糖葫芦', wait_seconds=5)
    # p.get_text(wandoujia, '后搜索框', wait_seconds=5)
    # sleep(3)
    # p.clear(wandoujia, '后搜索框', wait_seconds=5)
    # ------------------------------------------------------------------------------------
    # p.get_text(wandoujia, '前搜索框', simulate_key=True, wait_seconds=5) #不支持复制
    # p.click(wandoujia, '前搜索框', simulate_finger=True, wait_seconds=5)
    # p.get_text(wandoujia, '后搜索框', simulate_key=True, wait_seconds=5)
    # p.input(wandoujia, '后搜索框', '冰糖葫芦', simulate_key=True, wait_seconds=5)
    # p.get_text(wandoujia, '后搜索框', simulate_key=True, wait_seconds=5) #自己输入的可以复制
    # sleep(3)
    # p.clear(wandoujia, '后搜索框', simulate_key=True, wait_seconds=5)
    # p.get_text(wandoujia, '后搜索框', simulate_key=True, wait_seconds=5)
    # ------------------------------------------------------------------------------------
    # p.get_attribute(wandoujia, '前搜索框', 'long-clickable', wait_seconds=5)
    # p.get_attribute(wandoujia, '前搜索框', 'text', wait_seconds=5)
    # p.get_attribute(wandoujia, '前搜索框', 'hint', wait_seconds=5)
    # ------------------------------------------------------------------------------------
    # weiyun={'__name__':'腾讯微云', '文件名':(By.ID, 'com.qq.qcloud:id/office_input_et')}
    # p.get_text(weiyun, '文件名', wait_seconds=5)
    # p.get_text(weiyun, '文件名', simulate_key=True, wait_seconds=5)
    # p.input(weiyun, '文件名', '江山无限', wait_seconds=5)
    # sleep(2)
    # p.clear(weiyun, '文件名')
    # sleep(2)
    # p.input(weiyun, '文件名', '冰糖葫芦', simulate_key=True, wait_seconds=5)
    # p.get_text(weiyun, '文件名', simulate_key=True, wait_seconds=5)
    # p.clear(weiyun, '文件名', simulate_key=True)
    # ------------------------------------------------------------------------------------
    sleep(2)
    screenshot()
    sleep(3)
    p.quit_driver()