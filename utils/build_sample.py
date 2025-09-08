import json
import os
import re
from pprint import pprint
from typing import Dict, List

import pandas as pd
from customer_prompts_daily_process import setup_logger, get_summary, get_holiday_or_promo

logger = setup_logger(__name__)

class StructuredSampleBuilder:
    """
    结构化存储样本信息，并可灵活生成文本prompt
    """
    def __init__(self, tar, seq_len, forecast_len):
        self.tar = tar
        self.seq_len = seq_len
        self.forecast_len = forecast_len

    def _init_sample(self, forecast_date):
        forecast_end_date = (pd.to_datetime(forecast_date) + pd.Timedelta(days=self.forecast_len)).strftime('%Y-%m-%d')
        start_date = (pd.to_datetime(forecast_date) - pd.Timedelta(days=self.seq_len)).strftime('%Y-%m-%d')
        forecast_window = pd.date_range(start=forecast_date, periods=self.forecast_len, freq='D').tolist()
        history_window = pd.date_range(end=forecast_date, periods=self.seq_len, freq='D').tolist()[:-1]
        sample = {
            'instruction': '',
            'input': {
                'history_range': [start_date, forecast_date],
                'history_features': {},
                'future_range': [forecast_date, forecast_end_date],
                'future_features': {}
            },
            'output': []
        }
        return sample, forecast_window, history_window

    def _df_to_struct(self, sample, forecast_window, history_window, name, df: pd.DataFrame):
        if re.search('未来', name):
            df_ex = df[df.index.isin(forecast_window)]
            assert df_ex.index.tolist() == forecast_window, f"{name}: 未来型特征和预测窗口不匹配"
            sample['input']['future_features'][name] = {
                col: df_ex[col].tolist() for col in df_ex.columns
            }
        else:
            df_ex = df[df.index.isin(history_window)]
            assert df_ex.index.tolist() == history_window, f"{name}: 历史型特征和历史窗口不匹配"
            sample['input']['history_features'][name] = {
                col: df_ex[col].tolist() for col in df_ex.columns
            }

    def _build_instruction_and_output(self, sample, target, forecast_window, history_window):
        sample['instruction'] = target.loc[target.index.isin(history_window), self.tar].tolist()
        sample['output'] = target.loc[target.index.isin(forecast_window), self.tar].tolist()


    def build_sample(self, forecast_date, target: pd.DataFrame, df_dict: Dict[str, pd.DataFrame]):
        """
        构建单个样本
        """
        sample, forecast_window, history_window = self._init_sample(forecast_date)
        for name, df in df_dict.items():
            self._df_to_struct(sample, forecast_window, history_window, name, df)
        self._build_instruction_and_output(sample, target, forecast_window, history_window)
        return sample


    def input_to_prompt(self, input_dict):
        inp = input_dict
        prompt = f"基于历史数据以及历史型和未来型特征，预测未来{self.forecast_len}天的{self.tar}方案层的进线量。\n\n"
        prompt += f"{inp['history_range'][0]} 至 {inp['history_range'][1]} 共 {self.seq_len} 天的历史特征为:\n"
        for name, cols in inp['history_features'].items():
            prompt += f"\n{name}:\n"
            for col, vals in cols.items():
                prompt += f"  {col}: {','.join(map(str, vals))}\n"
        prompt += f"\n{inp['future_range'][0]} 至 {inp['future_range'][1]} 共 {self.forecast_len} 天的未来特征为:\n"
        for name, cols in inp['future_features'].items():
            prompt += f"\n{name}:\n"
            for col, vals in cols.items():
                prompt += f"  {col}: {','.join(map(str, vals))}\n"
        return prompt.strip()

    def sample_to_json_dict(self, sample):
        return {
            "instruction": (
                ','.join(map(str, sample['instruction']))
                if isinstance(sample['instruction'], list)
                else str(sample['instruction'])
            ),
            "input": self.input_to_prompt(sample['input']),
            "output": (
                ','.join(map(str, sample['output']))
                if isinstance(sample['output'], list)
                else str(sample['output'])
            )
        }

    def build_samples_by_date_range(self, forecast_date_list: List[str]):
        """
        输入日期列表，批量生成样本
        """
        all_samples = []
        for forecast_date in forecast_date_list:
            fact, info = get_summary(self.tar, self.seq_len, forecast_date, self.forecast_len)

            # cur_jxl, cur_opr, topK_cat_df, topK_cat_outline_df, region_weather_df, center_weather_df, weather_label, news_summary, future_df, output = info
            target_df, cur_opr, weather_label, future_df, output = info
            target_df = pd.concat([target_df, output])

            his_date_label_df = pd.DataFrame(
                index=pd.date_range(end=forecast_date, periods=self.seq_len, freq='D').tolist()[:-1])
            his_date_label_df['date_label'] = his_date_label_df.index.map(get_holiday_or_promo)

            # 添加各类特征
            df_dict = {
                "运营差错类": cur_opr,
                "日期标签": his_date_label_df,
                # "品类TopK": topK_cat_df,
                # "品类-维度TopK": topK_cat_outline_df,
                # "区域周均气温tempmax": center_weather_df,
                "未来型特征": future_df
            }

            try:
                sample = self.build_sample(forecast_date, target_df, df_dict)
                all_samples.append(sample)
            except Exception as e:
                print(f"skip {forecast_date} due to {e}")
        return all_samples

    def samples_to_json(self, samples: List[dict]):
        """
        批量转为json字符串
        """
        json_list = [self.sample_to_json_dict(s) for s in samples]
        return json.dumps(json_list, ensure_ascii=False, indent=2)

def save_samples_json(
    samples_json_str,   # json字符串
    tar,                # 目标名
    save_dir,           # 父目录
    mode,               # 'train' 或 'test'
    # start_date,         # 日期范围起
    # end_date            # 日期范围止
):
    # 生成子文件夹名和文件名
    folder_name = f"customer_dataset"
    folder_path = os.path.join(save_dir, folder_name)
    os.makedirs(folder_path, exist_ok=True)
    # 文件名加入tar
    file_name = f"{tar}_{mode}.json"
    file_path = os.path.join(folder_path, file_name)
    # 保存
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(samples_json_str)
    print(f"保存成功: {file_path}")
    return file_path


if __name__ == '__main__':

    # builder = StructuredSampleBuilder(tar, seq_len, forecast_len, forecast_date)
    # builder.build_sample(cur_jxl, df_dict)
    #
    # prompt = builder.to_prompt()
    # print(prompt)
    #
    # json_str = builder.sample_to_json_dict()
    # print(json_str)


    tar = 'bc电话_众客服'
    save_dir = '/Users/zhitonghui1/PycharmProjects/From_News_to_Forecast/data'
    builder = StructuredSampleBuilder(tar=tar, seq_len=14, forecast_len=11)

    # 训练集
    forecast_dates = pd.date_range(start='2025-03-01', end='2025-06-30').strftime('%Y-%m-%d').tolist()\
    + pd.date_range(start='2024-05-01', end='2024-08-07').strftime('%Y-%m-%d').tolist()
    samples = builder.build_samples_by_date_range(forecast_dates)
    json_str = builder.samples_to_json(samples)

    mode = 'train'  # 或 'test'
    save_samples_json(json_str, tar, save_dir, mode)

    # 验证集
    forecast_dates = pd.date_range(start='2025-07-01', end='2025-07-20').strftime('%Y-%m-%d').tolist()
    samples = builder.build_samples_by_date_range(forecast_dates)
    json_str = builder.samples_to_json(samples)
    mode = 'test'
    save_samples_json(json_str, tar, save_dir, mode)