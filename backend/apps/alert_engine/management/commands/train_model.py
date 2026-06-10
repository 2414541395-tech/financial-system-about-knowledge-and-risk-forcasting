"""
训练金融危机预警模型（随机森林 + SMOTE）
用法: python manage.py train_model
"""
import os
import pickle
import numpy as np
from django.core.management.base import BaseCommand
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

MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.dirname(__file__))
)), 'ml_model')
MODEL_PATH = os.path.join(MODEL_DIR, 'model_v1.pkl')
META_PATH = os.path.join(MODEL_DIR, 'model_meta.pkl')


class Command(BaseCommand):
    help = '训练随机森林危机预警模型并保存到 pkl 文件'

    def handle(self, *args, **options):
        self.stdout.write('========== 构建训练数据集 ==========')
        X, y, feature_names, col_means = build_training_dataset()

        n_pos = int(y.sum())
        n_neg = int(len(y) - n_pos)
        self.stdout.write(f'样本总数: {len(y)}, 正样本: {n_pos}, 负样本: {n_neg}')
        self.stdout.write(f'特征数: {len(feature_names)}')

        # SMOTE 过采样
        self.stdout.write('\n========== SMOTE 过采样 ==========')
        smote = SMOTE(random_state=42)
        X_res, y_res = smote.fit_resample(X, y)
        n_pos_res = int(y_res.sum())
        n_neg_res = int(len(y_res) - n_pos_res)
        self.stdout.write(f'SMOTE 后: 正样本 {n_pos_res}, 负样本 {n_neg_res}')

        # 划分训练集/测试集
        X_train, X_test, y_train, y_test = train_test_split(
            X_res, y_res, test_size=0.2, random_state=42, stratify=y_res,
        )

        # 训练模型
        self.stdout.write('\n========== 训练随机森林 ==========')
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

        self.stdout.write('\n========== 模型评估 ==========')
        self.stdout.write(f'准确率 (Accuracy):  {accuracy_score(y_test, y_pred):.4f}')
        self.stdout.write(f'精确率 (Precision): {precision_score(y_test, y_pred):.4f}')
        self.stdout.write(f'召回率 (Recall):    {recall_score(y_test, y_pred):.4f}')
        self.stdout.write(f'F1分数:             {f1_score(y_test, y_pred):.4f}')
        self.stdout.write(f'AUC-ROC:            {roc_auc_score(y_test, y_proba):.4f}')

        self.stdout.write('\n--- 分类报告 ---')
        self.stdout.write(classification_report(y_test, y_pred, target_names=['正常', '危机']))

        self.stdout.write('--- 混淆矩阵 ---')
        cm = confusion_matrix(y_test, y_pred)
        self.stdout.write(f'TN={cm[0][0]}, FP={cm[0][1]}, FN={cm[1][0]}, TP={cm[1][1]}')

        # 交叉验证
        cv_scores = cross_val_score(model, X_res, y_res, cv=5, scoring='roc_auc')
        self.stdout.write(f'\n5折交叉验证 AUC: {cv_scores.mean():.4f} (+/- {cv_scores.std() * 2:.4f})')

        # 特征重要性
        self.stdout.write('\n========== 特征重要性 ==========')
        importances = model.feature_importances_
        sorted_idx = np.argsort(importances)[::-1]
        for rank, idx in enumerate(sorted_idx, 1):
            name = feature_names[idx]
            display = FEATURE_DISPLAY.get(name, name)
            self.stdout.write(f'  {rank}. {display}: {importances[idx]:.4f}')

        # 保存模型
        os.makedirs(MODEL_DIR, exist_ok=True)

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

        self.stdout.write(self.style.SUCCESS(
            f'\n模型已保存到 {MODEL_PATH}'
        ))
