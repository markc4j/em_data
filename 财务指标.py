import pandas as pd 
import requests
from tqdm import tqdm
import time


def get_stock_perf_rpts(code) -> pd.DataFrame:
    """下载单只股票所有的历史业绩（一年四个报告期）"""
    url = "https://datacenter-web.eastmoney.com/api/data/v1/get"
    params = {
        "sortColumns": "REPORTDATE",
        "sortTypes": "-1",
        "pageSize": "50",
        "pageNumber": "1",
        "reportName": "RPT_LICO_FN_CPD",
        "columns": "ALL",
        "filter": f'(SECURITY_CODE="{code}")'
    }
    r = requests.get(url, params=params)
    data_json = r.json()
    big_df = pd.DataFrame()
    total_page = data_json["result"]["pages"]
    for page in tqdm(range(1, total_page + 1), leave=False):
        params.update(
            {
                "pageNumber": page,
            }
        )
        r = requests.get(url, params=params)
        data_json = r.json()
        temp_df = pd.DataFrame(data_json["result"]["data"])
        big_df = pd.concat(objs=[big_df, temp_df], ignore_index=True)
    columns_rename_mapping = {
            'SECURITY_CODE': '股票代码',
        'SECURITY_NAME_ABBR': '股票简称',
        'UPDATE_DATE': '报告更新时间',
        'EITIME': '公告实际发出时间',
        'REPORTDATE': '报告期',
        'TOTAL_OPERATE_INCOME': '营业总收入',
        'PARENT_NETPROFIT': '净利润',
        'WEIGHTAVG_ROE': 'ROE'
        }
    datetime_columns = ['报告更新时间', '公告实际发出时间', '报告期']
    big_df = big_df[list(columns_rename_mapping.keys())].rename(columns=columns_rename_mapping)
    for _ in datetime_columns:
        big_df[_] = pd.to_datetime(big_df[_])
    return big_df

profits = get_stock_perf_rpts('000408')