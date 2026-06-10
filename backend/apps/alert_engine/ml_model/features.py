"""
特征工程模块

为每个国家在每个观测时间点提取 10 个特征：
  1. GDP_growth       — 最近年度GDP增长率(%)
  2. CPI              — 最近年度CPI通胀率(%)
  3. unemployment     — 最近年度失业率(%)
  4. VIX_level        — 最近VIX收盘值
  5. VIX_change_3m    — VIX 3个月变化率(%)
  6. term_spread      — 10Y-2Y 国债利差(%)
  7. TED_spread       — TED利差(%)
  8. stock_return_1y  — 股指近1年收益率(%)
  9. debt_to_gdp      — 政府债务/GDP(%)  (世界银行，可能缺失)
 10. current_account  — 经常账户余额/GDP(%) (世界银行，可能缺失)

训练标签：
  label=1: 该国家-年份处于已知危机事件的影响范围内
  label=0: 正常年份
"""
import numpy as np
import pandas as pd
from datetime import date, timedelta
from django.db.models import Min

from apps.data_core.models import Country, MacroIndicator, MarketData, InterestRate
from apps.knowledge.models import CrisisEvent


FEATURE_NAMES = [
    'GDP_growth',
    'CPI',
    'unemployment',
    'VIX_level',
    'VIX_change_3m',
    'term_spread',
    'TED_spread',
    'stock_return_1y',
    'debt_to_gdp',
    'current_account',
]

FEATURE_DISPLAY = {
    'GDP_growth': 'GDP增长率',
    'CPI': 'CPI通胀率',
    'unemployment': '失业率',
    'VIX_level': '恐慌指数VIX',
    'VIX_change_3m': 'VIX近3月变化',
    'term_spread': '期限利差',
    'TED_spread': 'TED利差',
    'stock_return_1y': '股指年收益率',
    'debt_to_gdp': '政府债务/GDP',
    'current_account': '经常账户余额/GDP',
}

FEATURE_UNITS = {
    'GDP_growth': '%',
    'CPI': '%',
    'unemployment': '%',
    'VIX_level': '',
    'VIX_change_3m': '%',
    'term_spread': '%',
    'TED_spread': '%',
    'stock_return_1y': '%',
    'debt_to_gdp': '%',
    'current_account': '%',
}


def _latest_macro(country, indicator_name, before_year):
    """获取某个国家某个指标在指定年份之前的最新值"""
    row = (MacroIndicator.objects
           .filter(country=country, indicator_name=indicator_name, record_year__lte=before_year)
           .order_by('-record_year')
           .first())
    return float(row.value) if row and row.value else None


def _latest_rate(rate_type, before_date):
    """获取美国利率在指定日期之前的最新值"""
    row = (InterestRate.objects
           .filter(country_id=1, rate_type=rate_type, record_date__lte=before_date)
           .order_by('-record_date')
           .first())
    return float(row.value) if row and row.value else None


def _latest_vix(before_date):
    """获取VIX在指定日期之前的最新收盘价"""
    row = (MarketData.objects
           .filter(country_id=1, data_type='VIX', record_date__lte=before_date)
           .order_by('-record_date')
           .first())
    return float(row.close_price) if row and row.close_price else None


def _vix_change_3m(before_date):
    """VIX 3个月变化率(%)"""
    end_val = _latest_vix(before_date)
    start_date = before_date - timedelta(days=92)
    start_val = _latest_vix(start_date)
    if end_val and start_val and start_val != 0:
        return (end_val - start_val) / start_val * 100
    return None


def _stock_return_1y(country, before_date):
    """股指近1年收益率(%)"""
    end_row = (MarketData.objects
               .filter(country=country, data_type='stock_index', record_date__lte=before_date)
               .order_by('-record_date')
               .first())
    one_year_ago = before_date - timedelta(days=366)
    start_row = (MarketData.objects
                 .filter(country=country, data_type='stock_index', record_date__lte=one_year_ago)
                 .order_by('-record_date')
                 .first())
    if end_row and start_row and end_row.close_price and start_row.close_price:
        end_p = float(end_row.close_price)
        start_p = float(start_row.close_price)
        if start_p != 0:
            return (end_p - start_p) / start_p * 100
    return None


def extract_features_for_country(country, obs_date=None):
    """
    为某个国家在指定观测日期提取特征向量。

    返回: dict[str, float|None], 共 10 个特征
    """
    if obs_date is None:
        obs_date = date.today()

    obs_year = obs_date.year

    features = {
        'GDP_growth': _latest_macro(country, 'GDP_growth', obs_year),
        'CPI': _latest_macro(country, 'CPI', obs_year),
        'unemployment': _latest_macro(country, 'unemployment', obs_year),
        'VIX_level': _latest_vix(obs_date),
        'VIX_change_3m': _vix_change_3m(obs_date),
        'term_spread': _latest_rate('term_spread', obs_date),
        'TED_spread': _latest_rate('TED_spread', obs_date),
        'stock_return_1y': _stock_return_1y(country, obs_date),
        'debt_to_gdp': _latest_macro(country, 'debt_to_gdp', obs_year),
        'current_account': _latest_macro(country, 'current_account', obs_year),
    }

    return features


def _is_country_in_crisis(country, start_date, end_date, countries_involved):
    """判断某个国家是否在危机影响范围内"""
    if countries_involved and isinstance(countries_involved, list):
        return country.id in countries_involved
    major_crisis_country_ids = {1, 2, 3, 4, 5, 6, 7, 8, 9, 10}
    return country.id in major_crisis_country_ids


def build_training_dataset():
    """
    构建训练数据集。

    正样本：危机事件期间涉及的国家-年份
    负样本：非危机年份的正常数据

    返回: X (np.array), y (np.array), feature_names (list)
    """
    countries = list(Country.objects.all())
    crises = list(CrisisEvent.objects.all())
    years = range(2000, 2025)

    rows = []
    labels = []

    for country in countries:
        for y in years:
            obs_date = date(y, 12, 31)  # 年末快照，避免前视偏差

            # 检查是否有足够的市场数据
            has_data = MarketData.objects.filter(
                country=country, data_type='stock_index',
                record_date__lte=obs_date
            ).exists()
            if not has_data:
                continue

            features = extract_features_for_country(country, obs_date)

            # 至少需要 5 个非空特征才保留样本
            valid_count = sum(1 for v in features.values() if v is not None)
            if valid_count < 5:
                continue

            # 判断标签
            label = 0
            for crisis in crises:
                crisis_start = crisis.start_date
                crisis_end = crisis.end_date
                involved = crisis.countries_involved

                # 危机年份与该年有重叠
                if crisis_start.year <= y <= crisis_end.year:
                    if _is_country_in_crisis(country, crisis_start, crisis_end, involved):
                        label = 1
                        break

            # 构建特征向量，用均值填充缺失值
            feat_vec = [features[name] for name in FEATURE_NAMES]
            rows.append(feat_vec)
            labels.append(label)

    if not rows:
        raise RuntimeError('没有足够的训练数据，请先拉取宏观、市场和利率数据')

    X = np.array(rows, dtype=np.float64)
    y = np.array(labels, dtype=np.int32)

    # 用列均值填充 NaN
    col_means = np.nanmean(X, axis=0)
    nan_mask = np.isnan(X)
    for col_idx in range(X.shape[1]):
        if np.isnan(col_means[col_idx]):
            col_means[col_idx] = 0.0
        X[nan_mask[:, col_idx], col_idx] = col_means[col_idx]

    return X, y, FEATURE_NAMES, col_means
