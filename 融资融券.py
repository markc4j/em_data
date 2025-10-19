import pandas as pd 
import requests
from tqdm import tqdm
import time
import random
from datashop import SimpleDataShopper 


def get_stock_rzrq(code) -> pd.DataFrame:
    """下载单只股票所有的融资融券数据"""
    url = "https://datacenter-web.eastmoney.com/api/data/v1/get"
    params = {
        "sortColumns": "date",
        "sortTypes": "-1",
        "source": "WEB",
        "pageSize": "50",
        "pageNumber": "1",
        "reportName": "RPTA_WEB_RZRQ_GGMX",
        "columns": "ALL",
        "pageNo": "1",
        "filter": f'(scode="{code}")'
    }
    r = requests.get(url, params=params)
    data_json = r.json()
    big_df = pd.DataFrame()
    total_page = data_json["result"]["pages"]
    
    data_cache = SimpleDataShopper(name='stock_rzrq')
    for page in tqdm(range(1, total_page + 1), leave=False):
        page = str(page)
        params.update(
            {
                "pageNumber": page,
                "pageNo": page,
                "p": page
            }
        )
        
        _key = (code, page)
        if data_cache.dsp.has_data(_key):
            pass 
        else:
            time.sleep(1. + random.random())
            r = requests.get(url, params=params)
            data_json = r.json()
            temp_df = pd.DataFrame(data_json["result"]["data"])
            data_cache.dsp.store_data(_key, data=temp_df)
        temp_df = data_cache.dsp.fetch_data(_key)
        big_df = pd.concat(objs=[big_df, temp_df], ignore_index=True)
        
    
    columns_rename_mapping = {
        'RZYE': '融资余额',
        'RQYL': '融券余量',
        'RZRQYE': '融资融券余额',
        'RQYE': '融券余额',
        'RZRQYECZ': '融资融券余额差值',
        'SZ': '总市值',
        'RZYEZB': '融资余额占比',
        'RZMRE': '融资买入额',
        'RZMRE3D': '融资买入额3日',
        'RZMRE5D': '融资买入额5日',
        'RZMRE10D': '融资买入额10日',
        'RZCHE': '融资偿还额',
        'RZCHE3D': '融资偿还额3日',
        'RZCHE5D': '融资偿还额5日',
        'RZCHE10D': '融资偿还额10日',
        'RZJME': '融资净买入额',
        'RZJME3D': '融资净买入额3日',
        'RZJME5D': '融资净买入额5日',
        'RZJME10D': '融资净买入额10日',
        'RQMCL': '融券卖出量',
        'RQMCL3D': '融券卖出量3日',
        'RQMCL5D': '融券卖出量5日',
        'RQMCL10D': '融券卖出量10日',
        'RQCHL': '融券偿还量',
        'RQCHL3D': '融券偿还量3日',
        'RQCHL5D': '融券偿还量5日',
        'RQCHL10D': '融券偿还量10日',
        'RQJMG': '融券净卖股',
        'RQJMG3D': '融券净卖股3日',
        'RQJMG5D': '融券净卖股5日',
        'RQJMG10D': '融券净卖股10日',
        'SPJ': '收盘价',
        'ZDF': '涨跌幅',
        'RCHANGE3DCP': '过去三日涨跌幅',
        'RCHANGE5DCP': '过去五日涨跌幅',
        'RCHANGE10DCP': '过去十日涨跌幅',
    }
    datetime_columns = ['DATE']
    big_df = big_df.rename(columns=columns_rename_mapping)
    for _ in datetime_columns:
        big_df[_] = pd.to_datetime(big_df[_])
    return big_df

if __name__ == "__main__":
    rzrq = get_stock_rzrq('000408')