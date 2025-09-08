import pandas as pd
from typing import Dict, List, Union, Optional
from datetime import datetime, timedelta

from conf import conf
from customer_prompts_daily_process import get_summary


class StructuredSampleBuilder:
    """用于构建结构化样本的类"""
    
    def __init__(self, seq_len: int = 2):
        """
        初始化样本构建器
        
        Args:
            seq_len: 序列长度，用于节假日等时序特征的构建
        """
        self.seq_len = seq_len
        self.features = {}
        self.target_history = None
        self.news = None
        
    @staticmethod
    def df_to_list(df: pd.DataFrame, value_col: str = 'value', date_col: str = 'dt') -> List[Dict]:
        """
        将DataFrame转换为特定格式的列表
        
        Args:
            df: 输入的DataFrame
            value_col: 值列的名称
            date_col: 日期列的名称
            
        Returns:
            List[Dict]: 转换后的列表，每个元素为包含date和value的字典
        """
        # 确保 date_col 是普通列而不是索引
        df_copy = df.copy()
        if date_col in df_copy.index.names:
            df_copy = df_copy.reset_index()
        
        # 确保日期格式正确
        def format_date(d):
            if isinstance(d, str):
                # 如果已经是字符串，尝试转换为datetime再格式化
                try:
                    d = pd.to_datetime(d)
                except:
                    return str(d)[:10]  # 如果转换失败，直接截取前10个字符
            return d.strftime('%Y-%m-%d') if pd.notnull(d) else ''
        
        # 确保数值格式正确
        def format_value(v):
            try:
                return round(float(v), 1)
            except:
                return 0.0
            
        return [{
            "dt": format_date(row[date_col]),
            "value": format_value(row[value_col])
        } for _, row in df_copy.iterrows()]
    
    def add_time_series_feature(self, name: str, df: pd.DataFrame, columns: Optional[List[str]] = None) -> None:
        """
        添加时间序列特征
        
        Args:
            name: 特征组名称
            df: 包含特征的DataFrame
            columns: 要处理的列名列表，如果为None则处理除date外的所有列
        """
        # 创建DataFrame的副本以避免修改原始数据
        df_copy = df.copy()
        
        # 处理日期列
        if isinstance(df_copy.index, pd.DatetimeIndex):
            df_copy = df_copy.reset_index()
            df_copy = df_copy.rename(columns={'index': 'dt'})
        elif isinstance(df_copy.index, pd.MultiIndex):
            df_copy = df_copy.reset_index()
            # 找到日期列
            date_col = next((col for col in df_copy.columns if pd.api.types.is_datetime64_any_dtype(df_copy[col])), None)
            if date_col:
                df_copy = df_copy.rename(columns={date_col: 'dt'})
            else:
                raise ValueError("Cannot find date column in DataFrame")
        elif 'dt' not in df_copy.columns and any(pd.api.types.is_datetime64_any_dtype(df_copy[col]) for col in df_copy.columns):
            # 如果有其他日期列，找到第一个并重命名为dt
            date_col = next(col for col in df_copy.columns if pd.api.types.is_datetime64_any_dtype(df_copy[col]))
            df_copy = df_copy.rename(columns={date_col: 'dt'})
        
        if 'dt' not in df_copy.columns:
            raise ValueError("Cannot find date column in DataFrame")
            
        # 确保日期格式正确
        df_copy['dt'] = pd.to_datetime(df_copy['dt']).dt.strftime('%Y-%m-%d')
        
        # 获取要处理的列
        if columns is None:
            columns = [col for col in df_copy.columns if col != 'dt']
        
        self.features[name] = {}
        for col in columns:
            if col in df_copy.columns:  # 确保列存在
                # 创建一个只包含所需列的新DataFrame，并确保数值格式正确
                temp_df = pd.DataFrame({
                    'dt': df_copy['dt'],
                    'value': pd.to_numeric(df_copy[col], errors='coerce').round(1)
                })
                self.features[name][col] = self.df_to_list(temp_df)
            else:
                print(f"Warning: Column '{col}' not found in DataFrame")

    def get_holiday_promotion(self, dt):
        # 确保日期格式正确
        if isinstance(dt, str):
            try:
                dt = pd.to_datetime(dt).strftime('%Y-%m-%d')
            except:
                dt = str(dt)[:10]
        elif isinstance(dt, (pd.Timestamp, datetime)):
            dt = dt.strftime('%Y-%m-%d')
        else:
            dt = str(dt)[:10]
            
        res_list = []
        for item in conf.holidays:
            # 确保比较的日期格式一致
            holiday, start_date, end_date = item['name'], item['start_date'], item['end_date']
            print(start_date)
            start = pd.to_datetime(start_date).strftime('%Y-%m-%d')
            end = pd.to_datetime(end_date).strftime('%Y-%m-%d')
            if start <= dt <= end:
                res_list.append(holiday)
                
        for item in conf.promotions:
            promo, start_date, end_date = item['name'], item['start_date'], item['end_date']
            # 确保比较的日期格式一致
            start = pd.to_datetime(start_date).strftime('%Y-%m-%d')
            end = pd.to_datetime(end_date).strftime('%Y-%m-%d')
            if start <= dt <= end:
                res_list.append(promo)
                
        return ','.join(res_list)
    
    def add_event_feature(self, dates: List[str], holidays: List[str], promotions: List[str]) -> None:
        """
        添加事件特征（节假日、促销活动等）
        
        Args:
            dates: 日期列表
            holidays: 节假日日期列表
            promotions: 促销活动日期列表
        """

        self.features["节假日及促销活动"] = [
            {
                "dt": d,
                "is_holiday_or_promotion": self.get_holiday_promotion(d)
            }
            for d in dates[-self.seq_len:]
        ]
    
    def set_target_history(self, df: pd.DataFrame) -> None:
        """
        设置目标变量的历史数据
        
        Args:
            df: 包含目标变量历史数据的DataFrame
        """
        # 创建DataFrame的副本以避免修改原始数据
        df_copy = df.copy()
        
        # 确保 dt 是普通列而不是索引
        if 'dt' in df_copy.index.names:
            df_copy = df_copy.reset_index()
        
        # 如果输入的是单列DataFrame，需要将列名重命名为value
        if 'value' not in df_copy.columns:
            value_cols = [col for col in df_copy.columns if col != 'dt']
            if len(value_cols) != 1:
                raise ValueError("DataFrame must contain exactly one value column and one dt column")
            df_copy = df_copy.rename(columns={value_cols[0]: 'value'})
        
        # 确保列的顺序正确
        df_copy = df_copy[['dt', 'value']]
        
        self.target_history = self.df_to_list(df_copy)
    
    def set_news(self, news_summary: List[Dict]) -> None:
        """
        设置新闻数据
        
        Args:
            news_summary: 新闻摘要列表
        """
        self.news = news_summary
    
    def build(self, instruction: str, output: Dict) -> Dict:
        """
        构建最终的样本
        
        Args:
            instruction: 任务指令
            output: 包含预测目标信息的字典，需包含start_date、end_date和values字段
            
        Returns:
            Dict: 构建好的样本
        """
        if not self.target_history:
            raise ValueError("Target history has not been set")
            
        return {
            "instruction": instruction,
            "input": {
                "target_history": self.target_history,
                "features": self.features,
                "news": self.news or []
            },
            "output": output
        }

    def clear(self) -> None:
        """清除所有已添加的数据"""
        self.features = {}
        self.target_history = None
        self.news = None

def build_sample(start_date, back_window):

    tar = 'bc电话_众客服'
    end_date = str(pd.to_datetime(start_date)+timedelta(days=back_window))[:10]
    fact, info = get_summary(start_date, end_date)

    cur_jxl, cur_opr, topK_cat_df, topK_cat_outline_df, region_weather_df, center_weather_df, weather_label, news_summary, future_df, output = info

    builder = StructuredSampleBuilder(seq_len=2)

    # 添加目标变量历史数据
    # 处理多级索引的情况
    target_df = cur_jxl.copy()
    
    # 确保日期列存在
    if isinstance(target_df.index, pd.DatetimeIndex):
        target_df = target_df.reset_index()
        target_df = target_df.rename(columns={'index': 'dt'})
    elif isinstance(target_df.index, pd.MultiIndex):
        target_df = target_df.reset_index()
        # 找到日期列
        date_col = next((col for col in target_df.columns if pd.api.types.is_datetime64_any_dtype(target_df[col])), None)
        if date_col:
            target_df = target_df.rename(columns={date_col: 'dt'})
        else:
            raise ValueError("Cannot find date column in DataFrame")
            
    if tar in target_df.columns:
        # 创建包含dt和目标变量的DataFrame
        history_df = pd.DataFrame({
            'dt': pd.to_datetime(target_df['dt']).dt.strftime('%Y-%m-%d'),
            'value': target_df[tar].round(1)
        })
        builder.set_target_history(history_df)
    else:
        raise ValueError(f"Target column '{tar}' not found in DataFrame")

    # 添加各类特征
    feature_dfs = {
        "运营差错类": cur_opr,
        "品类TopK": topK_cat_df,
        # "品类-维度TopK": topK_cat_outline_df,
        "区域周均气温tempmax": center_weather_df
    }
    
    for name, df in feature_dfs.items():
        try:
            builder.add_time_series_feature(name, df)
        except Exception as e:
            print(f"Warning: Failed to process feature '{name}': {str(e)}")

    # 添加事件特征
    # 处理日期列表，确保格式正确
    dates = pd.date_range(start=start_date, end=str(pd.to_datetime(end_date) - timedelta(days=1))[0:10], freq='D')
    # 格式化日期
    dates = dates.strftime('%Y-%m-%d').tolist()

    builder.add_event_feature(
        dates=dates,
        holidays=conf.holidays,
        promotions=conf.promotions
    )

    # 添加新闻数据
    builder.set_news(news_summary)

    # 格式化开始和结束日期
    start_date = pd.to_datetime(output.index.min()).strftime('%Y-%m-%d')
    end_date = pd.to_datetime(output.index.max()).strftime('%Y-%m-%d')
    
    # 构建样本
    # 格式化输出值
    formatted_values = []
    for dt, value in zip(output.index, output[tar]):
        formatted_values.append({
            'dt': pd.to_datetime(dt).strftime('%Y-%m-%d'),
            'value': round(float(value), 1)
        })
    
    sample = builder.build(
        instruction=f"请基于下述历史业务数据、天气、活动及相关新闻，预测{start_date}至{end_date}每日bc电话_众客服进线量。",
        output={
            'start_date': start_date,
            'end_date': end_date,
            'values': formatted_values
        }
    )

    print(sample)


if __name__ == '__main__':
    for start_date in pd.date_range(start='2025-06-15', end='2025-07-17', freq='D').strftime('%Y-%m-%d').tolist():
        build_sample(start_date, 14)
