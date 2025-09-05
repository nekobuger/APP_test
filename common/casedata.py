import os, pandas
from common.log import log

project_path=os.path.dirname(os.path.dirname(__file__))

def read_casedata(xlsfile, columns=None, dtype=None):
    """
    功能：读取并处理用例
    参数：xlsfile为excel用例文件名，columns要读取的列名列表，dtype要转换数据类型的列名和类型字典
    返回值：二维用例列表[[用例信息, 页面地址, 页面字段多个列, 预期结果多个列, 数据库预期行数]]
    """
    xlsfile=os.path.join(project_path, 'data', xlsfile)
    try:
        data=pandas.read_excel(xlsfile, usecols=columns, dtype=dtype, keep_default_na=False)
        data['用例编号']=data['用例编号'].astype(str)
        case_info=data['用例编号']+'-'+data['用例标题']
        data.insert(0, '用例信息', case_info)
        del data['用例编号'], data['用例标题']
        if '数据库预期行数' in data.columns:
            data['数据库预期行数']=data['数据库预期行数'].apply(eval)
        cases=data.values.tolist()
        log().info(f'读用例文件{xlsfile}成功')
        return cases
    except BaseException as e:
        log().error(f'读用例文件{xlsfile}出错==错误类型：{type(e).__name__}==错误内容：{e}')
        exit()

if __name__=='__main__': #调试代码
    print(read_casedata('calc.xlsx'))