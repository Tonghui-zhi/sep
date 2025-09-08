import datetime
from datetime import timedelta
import json
import os
import re

import pandas as pd
from tqdm import tqdm

from conf import conf

from llm import OpenAILLM

import logging
import os

def setup_logger(log_file=None, level=logging.INFO):
    """
    创建并返回一个logger，既输出到控制台，也可以输出到文件
    """
    logger = logging.getLogger("my_logger")
    logger.setLevel(level)
    logger.propagate = False  # 不重复输出

    # 格式
    formatter = logging.Formatter(
        '[%(asctime)s] %(levelname)s: %(message)s', datefmt='%Y-%m-%d %H:%M:%S'
    )

    # 控制台handler
    if not logger.handlers:
        ch = logging.StreamHandler()
        ch.setLevel(level)
        ch.setFormatter(formatter)
        logger.addHandler(ch)

        # 文件handler
        if log_file is not None:
            os.makedirs(os.path.dirname(log_file), exist_ok=True)
            fh = logging.FileHandler(log_file, encoding='utf-8')
            fh.setLevel(level)
            fh.setFormatter(formatter)
            logger.addHandler(fh)
    return logger

os.makedirs('./logs', exist_ok=True)
logger = setup_logger(log_file='./logs/exp.log')


exp_prompt = """

你是一名数据分析专家，需要根据以下特征生成影响{fac}本周进线量周均值环比变化的客观事实。请严格基于数据，避免推测，按重要性降序列出3-5个核心事实。

### 输入数据  
1. **当期进线量明细**  
   - 近六周进线量周均值: {cur_jxl}  
   - 近六周主要品类相关的进线量周均值: {cur_cat_jxl_list}  
   - 近六周主要概要相关的进线量周均值: {cur_summary_jxl_list}
   - 近六周各运营特征差错量周均值: {cur_opr_error_list}
   - 近六周促销标识：{cur_promo_flag}
   - 近六周节假日标识：{cur_holiday_flag}
   - 近六周区域平均气温：{cur_avg_temp}
   - 近六周区域最高温：{cur_max_temp}
     
2. **历史同期进线量明细**  
   - 去年同期六周进线量周均值: {last_year_jxl}  
   - 去年同期六周主要品类相关的进线量周均值: {last_year_cat_jxl_list}  
   - 去年同期六周主要概要相关的进线量周均值: {last_year_summary_jxl_list}
   - 去年同期六周各运营特征差错量周均值: {last_year_opr_error_list}
   - 近六周促销标识：{last_year_promo_flag}
   - 近六周节假日标识：{last_year_holiday_flag}
   - 去年同期六周区域平均气温：{last_year_avg_temp}
   - 去年同期六周区域最高温：{last_year_max_temp}

### 输出要求  
- 每个事实需包含：  
  (1) **数据对比**（如"高温天数增加3天"）  
  (2) **关联影响**（如"导致空调维修需求上升"）  
  (3) **变化方向**（明确标注↑上升或↓下降）  
- 示例：  
  事实1: 本周[品类A]占比环比增加15%（上周20%→本周35%），主导进线量上升↑

"""

# 获取周维度数据


def get_weekly_data(df, start_date, end_date, time_pixel):
    # 筛选时间范围
    df = df.loc[(df['dt'] >= start_date) & (df['dt'] < end_date)].copy()
    df['dt'] = pd.to_datetime(df['dt'])

    # 取出数值型和文本型列
    num_cols = df.select_dtypes(include='number').columns
    text_cols = df.select_dtypes(include='object').columns.drop('dt', errors='ignore')

    # 多重索引兼容
    if isinstance(df.columns, pd.MultiIndex):
        # 找出数值型和文本型的多重索引列
        num_cols = [col for col in df.columns if pd.api.types.is_numeric_dtype(df[col])]
        text_cols = [col for col in df.columns if pd.api.types.is_object_dtype(df[col]) and (col != 'dt')]

    # 1. 数值型按周均值
    df_num = df.set_index('dt')[num_cols].resample(time_pixel).mean()

    # 2. 文本型按周众数
    result = df_num.copy()
    if len(text_cols) > 0:
        for col in text_cols:
            # 取每周出现最多的文本，如果全是NaN就填"无"
            tmp = df.set_index('dt')[col].resample(time_pixel).agg(lambda x: x.mode()[0] if not x.mode().empty else '无')
            result[col] = tmp

    return result

# 查看进线中涉及topK品类的日维度进线量
def get_topK_cat(res, k=None):
    select_sku = \
    res.groupby(['category_new']).agg({'qty': 'sum'}).reset_index().sort_values('qty', ascending=False).head(k)[
        'category_new'].values
    res_topK = res[res['category_new'].isin(select_sku)].groupby(['dt', 'category_new']).agg(
        {'qty': 'sum'}).reset_index().pivot(index='dt', columns='category_new', values='qty').reset_index()
    return res_topK

# 查看进线中品类的topK概要
def get_topK_outline(res, cate, k=None):
    outline_ratio = (res[res['category_new'].str.contains(cate)].groupby(['out_line'])['qty'].sum()/res[res['category_new'].str.contains(cate)]['qty'].sum()).to_frame()
    outline_value = res[res['category_new'].str.contains(cate)].groupby(['out_line'])['qty'].sum().to_frame()
    result = outline_value.join(outline_ratio, lsuffix='_val', rsuffix='_ratio').sort_values('qty_ratio', ascending=False)
    return '|'.join(result.index.tolist()[:k])

def get_cat_outline(res, sku, k=None):
    df_plot = res.groupby(['dt', 'category_new', 'out_line'])['qty'].sum().to_frame().reset_index()
    df_plot_sku = df_plot[df_plot['out_line'].str.contains(get_topK_outline(df_plot, sku, k=k))]
    df_plot_sku = df_plot_sku[df_plot_sku['category_new'] == sku].pivot(index='dt', columns=['category_new', 'out_line'], values='qty').reset_index(names='dt')
    return df_plot_sku

def clean_col_name(name):
    if name is None:
        return ""
    # 去除换行、制表符等不可见字符
    return re.sub(r'[\s\n\r\t]+', '', str(name))

def format_val(v):
    try:
        return f"{float(v):.2f}"
    except (ValueError, TypeError):
        return str(v)

def generate_weather_prompt(df, label_prefix="", seq_len=6):
    """
    df: 行索引为dt，列名自适应（如['tempmax', 'tempmin', ...]）
    """
    prompt = ""
    # 保证dt为时间索引
    if not hasattr(df.index, 'strftime'):
        df = df.copy()
        if 'dt' in df.columns:
            df.set_index('dt', inplace=True)

    # 只取最后seq_len条
    df = df.tail(seq_len)
    for dt, row in df.iterrows():
        vals_str = []
        for col in df.columns:
            if col == 'region':  # region单独前缀
                continue
            vals_str.append(f"{clean_col_name(col)}: {format_val(row[col])}")
        # region信息前缀
        region_str = f"{row['region']} " if 'region' in df.columns else ""
        prompt += f"\n- {label_prefix}{region_str}{dt.strftime('%Y-%m-%d')}: " + "，".join(vals_str)
    return prompt

def generate_weekly_prompt(df, label_prefix="", seq_len=2):
    prompt = ""
    if isinstance(df.columns, pd.MultiIndex):
        level_names = df.columns.names
        for col in df.columns:
            series = df[col].dropna()
            if len(series) == 0:
                continue
            vals = series.values[-seq_len:]
            weeks = series.index[-seq_len:]
            labels = "，".join([f"{name}: {val}" for name, val in zip(level_names, col)])
            prompt += f"\n- {label_prefix}{labels}（近{seq_len}周）：" + ", ".join([f"{w.strftime('%Y-%m-%d')}: {format_val(v)}" for w, v in zip(weeks, vals)])
    else:
        col_name = clean_col_name(df.columns.name)
        for col in df.columns:
            series = df[col].dropna()
            if len(series) == 0:
                continue
            vals = series.values[-seq_len:]
            weeks = series.index[-seq_len:]
            if col_name:
                prompt += f"\n- {label_prefix}{col_name}: {clean_col_name(col)}（近{seq_len}周）：" + ", ".join([f"{w.strftime('%Y-%m-%d')}: {v:.2f}" for w, v in zip(weeks, vals)])
            else:
                prompt += f"\n- {label_prefix}{clean_col_name(col)}（近{seq_len}周）：" + ", ".join([f"{w.strftime('%Y-%m-%d')}: {format_val(v)}" for w, v in zip(weeks, vals)])
    return prompt



def get_week_events(week_start, week_end, holidays, promotions):
    events = []
    # 检查节假日
    for h in holidays:
        h_start = pd.to_datetime(h["start_date"])
        h_end = pd.to_datetime(h["end_date"])
        # 只要有重叠就算
        if h_end >= week_start and h_start <= week_end:
            events.append(h["name"])
    # 检查促销
    for p in promotions:
        p_start = pd.to_datetime(p["start_date"])
        p_end = pd.to_datetime(p["end_date"])
        if p_end >= week_start and p_start <= week_end:
            events.append(p["name"])
    return events

def generate_week_event_prompt(df, holidays, promotions, seq_len=6):
    prompt = ""
    # 取最后seq_len周
    weeks = df.index[-seq_len:]
    for week_start in weeks:
        # 假设每周是周一到周日
        week_start = pd.to_datetime(week_start)
        week_end = week_start + pd.Timedelta(days=6)
        events = get_week_events(week_start, week_end, holidays, promotions)
        if events:
            event_str = "，".join(events)
        else:
            event_str = "无"
        prompt += f"\n- {week_start.strftime('%Y-%m-%d')}~{week_end.strftime('%Y-%m-%d')}：{event_str}"
    return prompt

def get_cur_prompt(
    cur_jxl, cur_opr, weather_label, future_df, target_df,
    seq_len=2
):
    prompt = f"本年度各维度近{seq_len}周数据如下："

    prompt += "\n【进线量】"
    prompt += generate_weekly_prompt(cur_jxl, seq_len=seq_len)

    prompt += "\n【运营差错类】"
    prompt += generate_weekly_prompt(cur_opr, seq_len=seq_len)

    # prompt += "\n【品类TopK】"
    # prompt += generate_weekly_prompt(topK_cat_df, seq_len=seq_len)
    #
    # prompt += "\n【品类-维度TopK】"
    # prompt += generate_weekly_prompt(topK_cat_outline_list, seq_len=seq_len)
    #
    # prompt += f"\n【区域周均气温{weather_label}】"
    # prompt += generate_weather_prompt(region_weekly_weather, seq_len=seq_len)
    #
    # prompt += f"\n【分中心周均气温{weather_label}】"
    # prompt += generate_weather_prompt(center_weekly_weather, seq_len=seq_len)

    prompt += "\n【节假日及促销活动】"
    prompt += generate_week_event_prompt(cur_jxl, conf.holidays, conf.promotions, seq_len=seq_len)

    # prompt += "\n 【新闻摘要】"
    # prompt += news_summary

    prompt += "\n 【未来特征】"
    prompt += generate_weekly_prompt(future_df, seq_len=seq_len)

    return prompt

def get_weather(df, center):
    # 读取天气数据


    # 各区域与城市的映射关系
    province_capital_map = {
        '大同': (
            ['北京', '天津', '济南', '太原', '石家庄', '呼和浩特'] +
            ['武汉', '长沙', '郑州', '南昌'] +
            ['成都', '重庆', '贵阳', '昆明', '拉萨', '成都'] +
            ['西安', '兰州', '西宁', '银川', '乌鲁木齐', '兰州']
        ),
        '宿迁': (
            ['南京', '上海', '杭州', '合肥'] +
            ['广州', '南宁', '海口', '福州', '香港'] +
            ['沈阳', '长春', '哈尔滨']
        ),
        '众客服': (
            ['北京', '天津', '济南', '太原', '石家庄', '呼和浩特'] +
            ['武汉', '长沙', '郑州', '南昌'] +
            ['成都', '重庆', '贵阳', '昆明', '拉萨', '成都'] +
            ['西安', '兰州', '西宁', '银川', '乌鲁木齐', '兰州'] +
            ['南京', '上海', '杭州', '合肥'] +
            ['广州', '南宁', '海口', '福州', '香港'] +
            ['沈阳', '长春', '哈尔滨']
        )
    }

    # 根据城市查找区域
    def find_region(city):
        for region, city_list in province_capital_map.items():
            if city in city_list:
                return region
        return None

    # 查看所有城市
    # print("所有城市：", df['city'].unique())
    # 添加区域字段
    df['region'] = df['city'].apply(find_region)
    # print("宿迁区域城市：", df[df['region'] == '宿迁']['city'].unique())

    # 按日期和区域聚合天气数据
    agg_dict = {
        'tempmax': 'mean',
        'tempmin': 'mean',
        'temp': 'mean',
        'humidity': 'mean',
        'windspeed': 'mean',
        'visibility': 'mean',
        'preciptype': lambda x: x.value_counts(normalize=True)  # 分布统计
    }
    res = df.groupby(['date', 'region']).agg(agg_dict).reset_index()
    res_zkf = df.groupby(['date']).agg(agg_dict).reset_index()
    res_zkf['region'] = center
    res = pd.concat([res, res_zkf], ignore_index=True)

    return res


def get_region_weather(df):

    province_capital_map = {
        '华北': ['北京', '天津', '济南', '太原', '石家庄', '呼和浩特'],
        '华东': ['南京', '上海', '杭州', '合肥'],
        '华南': ['广州', '南宁', '海口', '福州', '香港'],
        '华中': ['武汉', '长沙', '郑州', '南昌'],
        '西南': ['成都', '重庆', '贵阳', '昆明', '拉萨', '成都'],
        '西北': ['西安', '兰州', '西宁', '银川', '乌鲁木齐', '兰州'],
        '东北': ['沈阳', '长春', '哈尔滨']
    }

    res = {}

    def find_region(x):
        for k, v in province_capital_map.items():
            if x in v:
                return k
        return None

    # print(df['city'].unique())
    df['region'] = df['city'].apply(lambda x: find_region(x))
    # print(df[df['region'] == '东北']['city'].unique())
    res = df.groupby(['date', 'region']).agg(
        {'tempmax': 'mean', 'tempmin': 'mean', 'temp': 'mean', 'humidity': 'mean', 'windspeed': 'mean',
         'visibility': 'mean', 'preciptype': lambda x: x.value_counts(normalize=True)}).reset_index()

    return res

def get_news(news_df, start_date, end_date, sample_num=None):

    news_df = news_df[(news_df['create_date'] >= start_date) & (news_df['create_date'] <= end_date)]

    news_summary_prompt = f"""
    你是一名专业的新闻事实摘要分析师，任务是针对以下新闻，仅关注与物流客服进线（如投诉、咨询、问题单、异常等）相关的内容，提炼对进线量变化有直接影响的新闻摘要。请严格遵守以下规则：

    1. 如果新闻**与物流客服进线无关**，请仅输出：[IRRELEVANT]
    2. 如果新闻与进线相关，但**原文未出现具体数据（如涨幅、同比、数量等）**，请不要编造数字，也不要猜测，可以用“无具体数据”或留空。
    3. 仅保留与进线相关的信息，忽略其他内容。
    4. 输出结构如下：
        - 新闻摘要：
            - 时间地点事件：xxx
            - 影响分析：xxx
            - 原因归纳：xxx

    **示例1：有具体数据时**
    - 新闻摘要：
        - 时间地点事件：2025年4月23日，广东岭南地区，荔枝丰收，京东物流启用空运冷链保障48小时全国送达。
        - 影响分析：荔枝相关的时效类、破损类进线在4月下旬至5月预计同比增长70%，主要为配送延误和果品损坏投诉。
        - 原因归纳：荔枝保鲜期短且订单量大幅增加，导致运输压力上升，进线随之增加。

    **示例2：无具体数据时**
    - 新闻摘要：
        - 时间地点事件：2025年8月10日，江苏多地暴雨影响物流配送。
        - 影响分析：该事件导致相关地区进线量增加，具体增幅无数据。
        - 原因归纳：暴雨导致配送延迟，客户咨询和投诉增多。

    **示例3：新闻与进线无关时**
    [IRRELEVANT]

    ---
    请严格按照上述格式和要求输出。不要杜撰任何数据，不要输出与进线无关的信息。
    """
    news_summary_list = []
    news_summary_llm = OpenAILLM()

    if sample_num:
        news_df = news_df.sample(sample_num, random_state=42)  # 保证可复现

    logger.info(f'提取的新闻数量为 {len(news_df)}')

    for idx, row in tqdm(news_df.iterrows(), total=len(news_df)):
        prompt = (
                news_summary_prompt
                + f"\n create_date: {row['create_date']}\ncontent: {row['content']}\n"
        )
        try:
            summary_res = news_summary_llm(prompt)
        except Exception as e:
            logger.error(f"第{idx + 1}条新闻摘要接口异常: {row['create_date']}，错误信息: {str(e)}")
            summary_res = None

        if summary_res is None:
            logger.warning(f"第{idx + 1}条新闻摘要失败: {row['create_date']}")
            continue
        elif '[IRRELEVANT]' in summary_res:
            logger.info(f"第{idx + 1}条新闻摘要无关: {row['create_date']} {summary_res[:30]}...")
            continue
        else:
            logger.info(f"第{idx + 1}条新闻摘要成功: {row['create_date']} {summary_res[:30]}...")
            news_summary_list.append({
                'create_date': row['create_date'],
                'summary': summary_res.strip()
            })

    if not news_summary_list:
        logger.warning("没有任何有效的新闻摘要")
        return ""

    summary_df = pd.DataFrame(news_summary_list)

    # 生成Markdown格式内容，每条新闻一个二级标题+摘要
    md_lines = []
    for _, row in summary_df.iterrows():
        md_lines.append(f"## {row['create_date']}\n")
        md_lines.append(row['summary'])
        md_lines.append("")  # 换行

    md_content = "\n".join(md_lines)

    dir_path = conf.SavePath.news_md_path
    os.makedirs(dir_path, exist_ok=True)
    file_path = os.path.join(dir_path, f'news_summary_{start_date}_{end_date}.md')

    # 保存为md文件
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(md_content)

    logger.info(f"已保存Markdown摘要到 {file_path}")

    return md_content


def extract_dates_from_md(md_content):
    """
    从md文件内容中抽取所有日期（适配以'## YYYY-MM-DD'开头的日期标题）
    """
    # 匹配以'## '开头，后面跟YYYY-MM-DD的行
    date_pattern = re.compile(r'^##\s+(\d{4}-\d{2}-\d{2})')

    dates = set()
    for line in md_content.splitlines():
        match = date_pattern.match(line.strip())
        if match:
            date_str = match.group(1)
            try:
                date = pd.to_datetime(date_str, errors='coerce')
                if pd.notnull(date):
                    dates.add(date.strftime('%Y-%m-%d'))
            except Exception:
                continue
    return dates

def daterange(start_date, end_date):
    """生成日期范围"""
    start = pd.to_datetime(start_date)
    end = pd.to_datetime(end_date)
    days = (end - start).days
    return [(start + timedelta(days=i)).strftime('%Y-%m-%d') for i in range(days+1)]

def read_news_summary(start_date, end_date):
    folder = '/Users/zhitonghui1/PycharmProjects/sep/data/news_summary'
    filename = f'news_summary.md'
    file_path = os.path.join(folder, filename)

    news_csv_path = '/Users/zhitonghui1/PycharmProjects/causal_discovery/news_extract/wechat_data/wechat_data_2025_08_05.csv'

    all_dates = set(daterange(start_date, end_date))
    content = ""
    md_dates = set()

    # 1. 如果md文件存在，读取内容和已有日期
    if os.path.isfile(file_path):
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        md_dates = extract_dates_from_md(content)
        md_dates = pd.date_range(start=min(pd.to_datetime(list(md_dates))),
                                end=max(pd.to_datetime(list(md_dates)))
                                ).strftime('%Y-%m-%d').tolist()
        md_dates = set(md_dates)
        logger.info(f"已存在{md_dates}的新闻摘要，加载历史摘要")
    else:
        logger.info(f"不存在{start_date}_{end_date}的新闻摘要，将新建摘要文件")

    # 2. 计算缺失日期补集
    missing_dates = all_dates - md_dates

    # 3. 如果有缺失日期，从csv补充
    if missing_dates:
        logger.info(f"新闻摘要文件中缺失日期: {sorted(missing_dates)}，尝试补全")
        news_df = pd.read_csv(news_csv_path)
        # 假设csv中日期字段叫'create_date'
        news_df['create_date'] = pd.to_datetime(news_df['create_date']).dt.strftime('%Y-%m-%d')
        missing_news = news_df[news_df['create_date'].isin(missing_dates)]
        # 生成补充摘要
        if not missing_news.empty:
            news_summary = get_news(missing_news, min(missing_dates), max(missing_dates))
            # 追加到md内容后面
            content = content.rstrip() + '\n\n' + news_summary
        else:
            logger.warning(f"CSV中未找到缺失日期的新闻记录")
    else:
        logger.info("新闻摘要文件已覆盖所有日期，无需补充")

    # 4. 保存（覆盖写入）md文件
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)

    return content


def date_to_chinese_weekday(date_str):
    """
    输入: 日期字符串，格式为 'YYYY-MM-DD'
    输出: 汉字星期几
    """
    weekdays = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"]
    date_obj = datetime.datetime.strptime(date_str, "%Y-%m-%d")
    # Python的weekday()方法，周一是0，周日是6
    return weekdays[date_obj.weekday()]


def get_holiday_or_promo(x):
    holiday_list = []
    holiday_list.append(date_to_chinese_weekday(str(x)[0:10]))
    for row in conf.holidays:
        if row['start_date'] <= str(x)[0:10] <= row['end_date']:
            holiday_list.append(row['name'])
    for row in conf.promotions:
        if row['start_date'] <= str(x)[0:10] <= row['end_date']:
            holiday_list.append(row['name'])
    return f'{str(x)[0:10]}: ' + ','.join(holiday_list) + ';'


def get_summary(tar, seq_len, end_date, forecast_length):
    start_date = str(pd.to_datetime(end_date) - pd.Timedelta(days=seq_len))[:10]

    forecast_end_date = (pd.to_datetime(end_date) + pd.DateOffset(days=forecast_length)).strftime('%Y-%m-%d')

    center = tar.split('_')[1]
    weather_label = 'tempmax'
    pixel = 'D'
    waybill_label = 'waybill_forecast'

    # 原始特征
    ori_df = pd.read_csv(r'/Users/zhitonghui1/Downloads/客服进线量特征查询2_20250804161603_zhitonghui1_保密信息_请勿外传.csv')
    df = get_weekly_data(ori_df, start_date, end_date, pixel)
    df = df.rename(columns=conf.cols_name_dict)  # 转为中文
    cur_jxl = df[[tar]]
    cur_opr = df[list(set(list(conf.zkf_hotline.keys())).intersection(set(df.columns.tolist())))]

    # 品类特征
    # cate_df = pd.read_csv(rf'/Users/zhitonghui1/VScodeProject/note/运营指标分析/品类描述/众客服电话25大促品类描述_二次加工后.csv')
    # cate_df = cate_df[cate_df['fzx'].str.contains(tar.split('_')[1])]
    # cate_df.drop(columns=[x for x in cate_df.columns if re.search('Unnamed', x)], inplace=True)
    # topK_cat_df = get_topK_cat(cate_df, k=3)
    # topK_cat_df = get_weekly_data(topK_cat_df, start_date, end_date, pixel)
    #
    # # 品类概要特征
    # topK_cat_outline_list = []
    # for sku in topK_cat_df.columns[1:]:
    #     topK_cat_outline_list.append(get_cat_outline(cate_df, sku, k=3))
    # topK_cat_outline_df = pd.concat(topK_cat_outline_list)
    # topK_cat_outline_df = get_weekly_data(topK_cat_outline_df, start_date, end_date, pixel)
    #
    # weather_dir = r'/Users/zhitonghui1/PycharmProjects/causal_discovery/news_extract/weather_data/'
    # weather_file = r'weather_data_2025-06-01_2025-07-17.xlsx'
    # weather_file1 = r'weather_data_2025-07-18_2025-07-20.xlsx'
    # weather_file2 = r'weather_data_2025-07-21_2025-08-03.xlsx'
    #
    # df = pd.read_excel(os.path.join(weather_dir, weather_file))
    # df1 = pd.read_excel(os.path.join(weather_dir, weather_file1))
    # df2 = pd.read_excel(os.path.join(weather_dir, weather_file2))
    # df = pd.concat([df, df1, df2], ignore_index=True)

    # # 七区天气特征
    # region_weather_df = get_region_weather(df).rename(columns={'date': 'dt'})
    # region_weather_df = region_weather_df[region_weather_df['region'].isin(conf.center_region_map[center])]
    # region_weather_df = region_weather_df.pivot(index='dt', columns='region', values=weather_label).reset_index()
    # region_weather_df = get_weekly_data(region_weather_df, start_date, end_date, pixel)
    #
    # # 分中心天气特征
    # ori_center_weather_df = get_weather(df, center).rename(columns={'date': 'dt'})
    # ori_center_weather_df = ori_center_weather_df.loc[ori_center_weather_df['region']==center, ['dt', weather_label]]
    # center_weather_df = get_weekly_data(ori_center_weather_df, start_date, end_date, pixel)

    # 新闻特征
    # 检测是否已经存在对应日期的新闻摘要
    # news_summary = read_news_summary(start_date, end_date)

    # 未来型特征
    future_df = pd.DataFrame(index=pd.date_range(start=end_date, end=str(pd.to_datetime(forecast_end_date) - timedelta(days=1))[0:10], freq='D'))

    ## 1. 是否是促销节假日
    future_df['is_holiday_promo'] = future_df.index.map(lambda x: get_holiday_or_promo(x))

    ## 2. 预测运单
    future_df['waybill_forecast'] = get_weekly_data(ori_df[['dt', waybill_label]], end_date, forecast_end_date, 'D')

    ## 3. 天气
    # future_df['center_weather_forecast'] = get_weekly_data(ori_center_weather_df, end_date, forecast_end_date, 'D')

    # 目标值
    target = get_weekly_data(ori_df, end_date, forecast_end_date, pixel)
    target = target.rename(columns=conf.cols_name_dict)
    target = target[[tar]]

    # prompt = get_cur_prompt(cur_jxl, cur_opr, topK_cat_df, topK_cat_outline_df, region_weather_df, center_weather_df, weather_label, news_summary, future_df, target)
    prompt = get_cur_prompt(cur_jxl, cur_opr,  weather_label, future_df, target)
    # print(prompt)

    return prompt, (cur_jxl, cur_opr, weather_label, future_df, target)


def get_prompt():
    tar, start_date, end_date, forecast_length = 'bc电话_大同', 14, '2025-07-17', 11
    fact, _ = get_summary(tar, start_date, end_date, forecast_length)

    SUMMARIZE_INSTRUCTION = f"""请根据以下事实，总结所有与物流客服进线量相关的关键信息。
    事实列表：
    {fact}

    关键信息："""


    return SUMMARIZE_INSTRUCTION

def get_pred_prompt(summary):
    PREDICT_INSTRUCTION = f"""请根据以下事实，判断它们对下周物流客服进线量走势的总体影响，并按照如下格式作答：
    (1) 走势判断：请选择“上升”或“下降”。
    (2) 理由说明：请用简短的一段话说明判断依据。


    事实列表：
    {summary}

    走势判断："""
    return PREDICT_INSTRUCTION


if __name__ == "__main__":
    prompt = get_prompt()
    summary_llm = OpenAILLM()
    summary = summary_llm(prompt)
    print(summary)

    predict = get_pred_prompt(summary)
    pred_llm = OpenAILLM()
    pred = pred_llm(predict)
    print(pred)

    # 获取当前时间，格式化为文件名字符串
    now = datetime.datetime.now()
    time_str = now.strftime("%Y%m%d_%H%M%S")
    filename = f"result_{time_str}.md"

    # 目标目录
    dir_path = "./explain_result"
    os.makedirs(dir_path, exist_ok=True)  # 若目录不存在则创建

    file_path = os.path.join(dir_path, filename)

    # 写入 Markdown 文件
    try:
        with open(file_path, "w", encoding="utf-8") as f:
            f.write("# 总结\n\n")
            f.write(summary)
            f.write("\n\n---\n\n")
            f.write("# 预测\n\n")
            f.write(pred)
        print(f"结果已保存到 {file_path}")
    except Exception as e:
        print(f"写入文件时出错: {e}")