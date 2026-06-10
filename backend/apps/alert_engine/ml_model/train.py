"""
训练金融危机预警模型（随机森林 + SMOTE）

可与 features.py 配合使用：
  - build_training_dataset() 提供 X, y
  - 10 个特征，标签 0=正常 / 1=危机年份

用法:
  cd backend
  python -m apps.alert_engine.ml_model.train

或在 Django shell 中:
  from apps.alert_engine.ml_model.train import run_training
  run_training()
"""
import os
import pickle
import sys

import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, BASE_DIR)

import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'crisis_system.settings')
django.setup()

from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, classification_report, confusion_matrix,
)
from imblearn.over_sampling import SMOTE

from apps.alert_engine.ml_model.features import (
    build_training_dataset, FEATURE_NAMES, FEATURE_DISPLAY,
)

MODEL_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(MODEL_DIR, 'model_v1.pkl')
META_PATH = os.path.join(MODEL_DIR, 'model_meta.pkl')


def run_training():
    print('========== 构建训练数据集 ==========')
    X, y, feature_names, col_means = build_training_dataset()

    n_pos = int(y.sum())
    n_neg = int(len(y) - n_pos)
    print(f'样本总数: {len(y)}, 正样本: {n_pos}, 负样本: {n_neg}')
    print(f'特征数: {len(feature_names)}')

    # SMOTE 过采样
    print('\n========== SMOTE 过采样 ==========')
    smote = SMOTE(random_state=42)
    X_res, y_res = smote.fit_resample(X, y)
    n_pos_res = int(y_res.sum())
    n_neg_res = int(len(y_res) - n_pos_res)
    print(f'SMOTE 后: 正样本 {n_pos_res}, 负样本 {n_neg_res}')

    # 划分训练集/测试集
    X_train, X_test, y_train, y_test = train_test_split(
        X_res, y_res, test_size=0.2, random_state=42, stratify=y_res,
    )

    # 训练随机森林
    print('\n========== 训练随机森林 ==========')
    model = RandomForestClassifier(
        n_estimators=200,
        max_depth=10,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42,
        n_jobs=-1,
    )
    model.fit(X_train, y_train)

    # 评估
    y_pred = model.predict(X_test)
    y_proba = model.predict_proba(X_test)[:, 1]

    print('\n========== 模型评估 ==========')
    print(f'准确率 (Accuracy):  {accuracy_score(y_test, y_pred):.4f}')
    print(f'精确率 (Precision): {precision_score(y_test, y_pred):.4f}')
    print(f'召回率 (Recall):    {recall_score(y_test, y_pred):.4f}')
    print(f'F1分数:             {f1_score(y_test, y_pred):.4f}')
    print(f'AUC-ROC:            {roc_auc_score(y_test, y_proba):.4f}')

    print('\n--- 分类报告 ---')
    print(classification_report(y_test, y_pred, target_names=['正常', '危机']))

    print('--- 混淆矩阵 ---')
    cm = confusion_matrix(y_test, y_pred)
    print(f'TN={cm[0][0]}, FP={cm[0][1]}, FN={cm[1][0]}, TP={cm[1][1]}')

    # 交叉验证
    cv_scores = cross_val_score(model, X_res, y_res, cv=5, scoring='roc_auc')
    print(f'\n5折交叉验证 AUC: {cv_scores.mean():.4f} (+/- {cv_scores.std() * 2:.4f})')

    # 特征重要性
    print('\n========== 特征重要性 ==========')
    importances = model.feature_importances_
    sorted_idx = np.argsort(importances)[::-1]
    for rank, idx in enumerate(sorted_idx, 1):
        name = feature_names[idx]
        display = FEATURE_DISPLAY.get(name, name)
        print(f'  {rank}. {display}: {importances[idx]:.4f}')

    # 保存模型和元数据
    with open(MODEL_PATH, 'wb') as f:
        pickle.dump(model, f)

    meta = {
        'feature_names': feature_names,
        'col_means': col_means,
        'model_version': 'v1.0',
        'n_features': len(feature_names),
        'n_samples': len(y),
        'n_pos': n_pos,
        'n_neg': n_neg,
        'auc': float(roc_auc_score(y_test, y_proba)),
        'f1': float(f1_score(y_test, y_pred)),
        'feature_importance': {
            feature_names[i]: float(importances[i])
            for i in sorted_idx
        },
    }
    with open(META_PATH, 'wb') as f:
        pickle.dump(meta, f)

    print(f'\n模型已保存到 {MODEL_PATH}')
    print(f'元数据已保存到 {META_PATH}')
    return model, meta


if __name__ == '__main__':
    run_training()
