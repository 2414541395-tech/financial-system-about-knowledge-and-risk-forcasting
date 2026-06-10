"""
预测推理模块
加载训练好的模型，为指定国家生成危机概率预测。
如果模型文件不存在，回退到规则评分模式。
"""
import os
import pickle
import numpy as np
from datetime import date

from apps.data_core.models import Country
from .features import (
    extract_features_for_country,
    FEATURE_NAMES,
    FEATURE_DISPLAY,
    FEATURE_UNITS,
)

MODEL_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(MODEL_DIR, 'model_v1.pkl')
META_PATH = os.path.join(MODEL_DIR, 'model_meta.pkl')

_model = None
_meta = None


def _load_model():
    global _model, _meta
    if _model is not None:
        return _model, _meta
    if os.path.exists(MODEL_PATH):
        with open(MODEL_PATH, 'rb') as f:
            _model = pickle.load(f)
        if os.path.exists(META_PATH):
            with open(META_PATH, 'rb') as f:
                _meta = pickle.load(f)
        return _model, _meta
    return None, None


def _impute(features, col_means, feature_names):
    """用训练集列均值填充缺失特征"""
    vec = np.array([features.get(name) for name in feature_names], dtype=np.float64)
    nan_mask = np.isnan(vec)
    for i in range(len(vec)):
        if nan_mask[i]:
            vec[i] = col_means[i] if col_means is not None else 0.0
    return vec.reshape(1, -1)


def _classify_risk(probability):
    if probability >= 0.7:
        return 'critical'
    elif probability >= 0.5:
        return 'high'
    elif probability >= 0.3:
        return 'medium'
    else:
        return 'low'


def _rule_based_score(features):
    """
    回退方案：规则评分（模型未训练时使用）
    各指标的预警方向：
      GDP_growth:      越低越危险（<2%）
      CPI:             过高(>5%)或过低(<0%)危险
      unemployment:    越高越危险（>7%）
      VIX_level:       越高越危险（>25）
      VIX_change_3m:   正变化越大越危险
      term_spread:     负值(倒挂)危险
      TED_spread:      越高越危险（>1%）
      stock_return_1y: 负收益危险
    """
    score = 0.0

    # GDP_growth
    gdp = features.get('GDP_growth')
    if gdp is not None:
        if gdp < 0:
            score += 0.20
        elif gdp < 2:
            score += 0.10
        elif gdp < 4:
            score += 0.02

    # CPI
    cpi = features.get('CPI')
    if cpi is not None:
        if cpi < 0:
            score += 0.15
        elif cpi > 8:
            score += 0.15
        elif cpi > 5:
            score += 0.08

    # unemployment
    unemp = features.get('unemployment')
    if unemp is not None:
        if unemp > 10:
            score += 0.20
        elif unemp > 7:
            score += 0.12
        elif unemp > 5:
            score += 0.05

    # VIX_level
    vix = features.get('VIX_level')
    if vix is not None:
        if vix > 35:
            score += 0.20
        elif vix > 25:
            score += 0.12
        elif vix > 20:
            score += 0.05

    # VIX_change_3m
    vix_chg = features.get('VIX_change_3m')
    if vix_chg is not None:
        if vix_chg > 50:
            score += 0.15
        elif vix_chg > 20:
            score += 0.08
        elif vix_chg > 5:
            score += 0.03

    # term_spread
    ts = features.get('term_spread')
    if ts is not None:
        if ts < -0.5:
            score += 0.20
        elif ts < 0:
            score += 0.12

    # TED_spread
    ted = features.get('TED_spread')
    if ted is not None:
        if ted > 2:
            score += 0.15
        elif ted > 1:
            score += 0.08

    # stock_return_1y
    ret = features.get('stock_return_1y')
    if ret is not None:
        if ret < -30:
            score += 0.20
        elif ret < -15:
            score += 0.12
        elif ret < -5:
            score += 0.05

    probability = min(max(score, 0.01), 0.99)
    risk_level = _classify_risk(probability)

    # 构建特征重要性（规则权重）
    feature_importance = _rule_feature_importance(features)

    return probability, risk_level, feature_importance


def _rule_feature_importance(features):
    """估算各特征在当前预测中的贡献度（规则模式），保留原始贡献值"""
    rules = [
        ('GDP_growth', lambda v: 0.20 if v < 0 else (0.10 if v < 2 else (0.02 if v < 4 else 0))),
        ('CPI', lambda v: 0.15 if v is not None and (v < 0 or v > 8) else (0.08 if v is not None and v > 5 else 0)),
        ('unemployment', lambda v: 0.20 if v is not None and v > 10 else (0.12 if v is not None and v > 7 else (0.05 if v is not None and v > 5 else 0))),
        ('VIX_level', lambda v: 0.20 if v is not None and v > 35 else (0.12 if v is not None and v > 25 else (0.05 if v is not None and v > 20 else 0))),
        ('VIX_change_3m', lambda v: 0.15 if v is not None and v > 50 else (0.08 if v is not None and v > 20 else (0.03 if v is not None and v > 5 else 0))),
        ('term_spread', lambda v: 0.20 if v is not None and v < -0.5 else (0.12 if v is not None and v < 0 else 0)),
        ('TED_spread', lambda v: 0.15 if v is not None and v > 2 else (0.08 if v is not None and v > 1 else 0)),
        ('stock_return_1y', lambda v: 0.20 if v is not None and v < -30 else (0.12 if v is not None and v < -15 else (0.05 if v is not None and v < -5 else 0))),
    ]
    contributions = []
    for name, fn in rules:
        val = features.get(name)
        try:
            contrib = fn(val)
        except Exception:
            contrib = 0
        contributions.append({
            'feature': name,
            'display_name': FEATURE_DISPLAY.get(name, name),
            'importance': round(contrib, 4),
        })
    contributions.sort(key=lambda x: x['importance'], reverse=True)
    return contributions


def predict_country(country_id):
    """
    为指定国家生成危机预警预测。

    返回:
        dict: {
            'country': {...},
            'probability': float,
            'risk_level': str,
            'indicator_snapshot': {...},
            'feature_importance': [...],
            'model_version': str,
            'alert_date': str,
            'recommendation': str,
        }
    """
    country = Country.objects.get(id=country_id)
    obs_date = date.today()
    features = extract_features_for_country(country, obs_date)

    model, meta = _load_model()

    if model is not None:
        col_means = meta.get('col_means', None) if meta else None
        X = _impute(features, col_means, FEATURE_NAMES)
        probability = float(model.predict_proba(X)[0][1])
        risk_level = _classify_risk(probability)

        # 特征重要性（来自模型训练时的全局重要性）
        if meta and 'feature_importance' in meta:
            fi = meta['feature_importance']
            feature_importance = [
                {
                    'feature': name,
                    'display_name': FEATURE_DISPLAY.get(name, name),
                    'importance': round(fi.get(name, 0), 4),
                }
                for name in FEATURE_NAMES
            ]
        else:
            importances = model.feature_importances_
            feature_importance = [
                {
                    'feature': FEATURE_NAMES[i],
                    'display_name': FEATURE_DISPLAY.get(FEATURE_NAMES[i], FEATURE_NAMES[i]),
                    'importance': round(float(importances[i]), 4),
                }
                for i in range(len(FEATURE_NAMES))
            ]

        model_version = meta.get('model_version', 'v1.0') if meta else 'v1.0'
        feature_importance.sort(key=lambda x: x['importance'], reverse=True)
    else:
        # 回退到规则评分模式
        probability, risk_level, feature_importance = _rule_based_score(features)
        model_version = 'rule_based'

    # 构建指标快照
    indicator_snapshot = {}
    for name in FEATURE_NAMES:
        val = features.get(name)
        indicator_snapshot[name] = {
            'value': round(val, 4) if val is not None else None,
            'unit': FEATURE_UNITS.get(name, ''),
            'display_name': FEATURE_DISPLAY.get(name, name),
        }

    # 生成文字建议
    recommendation = _generate_recommendation(risk_level, probability, features)

    return {
        'country': {
            'id': country.id,
            'name': country.name,
            'code': country.code,
            'flag_emoji': country.flag_emoji,
        },
        'probability': round(probability, 4),
        'risk_level': risk_level,
        'indicator_snapshot': indicator_snapshot,
        'feature_importance': feature_importance,
        'model_version': model_version,
        'alert_date': obs_date.isoformat(),
        'recommendation': recommendation,
    }


def _generate_recommendation(risk_level, probability, features):
    level_text = {
        'critical': '严重',
        'high': '高',
        'medium': '中等',
        'low': '低',
    }

    parts = [f'当前风险处于{level_text.get(risk_level, "未知")}水平（概率 {probability:.1%}）。']

    ts = features.get('term_spread')
    if ts is not None and ts < 0:
        parts.append('期限利差倒挂，历史上多在经济衰退前出现，需高度关注。')
    elif ts is not None and ts < 0.5:
        parts.append('期限利差偏低，经济增长动能可能减弱。')

    vix = features.get('VIX_level')
    if vix is not None and vix > 30:
        parts.append('VIX处于高位，市场恐慌情绪显著。')
    elif vix is not None and vix > 25:
        parts.append('VIX偏高，市场不确定性加大。')

    ret = features.get('stock_return_1y')
    if ret is not None and ret < -10:
        parts.append(f'股指年内下跌 {ret:.0f}%，资产价格大幅回调。')

    unemp = features.get('unemployment')
    if unemp is not None and unemp > 7:
        parts.append('失业率较高，经济基本面料承压。')

    return ' '.join(parts)
