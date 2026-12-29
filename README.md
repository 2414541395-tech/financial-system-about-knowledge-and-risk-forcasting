我好像上传了很多_pyc_类似这种，豆包说是缓存文件不用git但是因为在backend里面我怕上传少了运行不了项目于是也传了上了如果发现确实没有后续大家可以删掉
# 金融风险预测和知识库系统
基于 Django + Vue 开发的前后端分离毕业设计项目，实现数据浏览、风险预警、模拟推演、历史回放与知识库功能

## 前置准备（必须先安装以下软件）
运行项目前，请确保本地已安装：
1. Python 3.11
2. Node.js（前端运行依赖）
3. MySQL / PostgreSQL 数据库

## 📁 项目结构

reflash/

├── backend/ # Django 后端
├── frontend/ # Vue 前端
├── database/ # 数据库 SQL 脚本
└── .gitignore
---

## ✨ 主要功能
- 📈 部分国家金融数据采集、存储、展示
- ⚠️ 金融风险预警分析
- 🎮 金融危机历史事件情景模拟与回放
- 📊 知识库


## 后端启动（Django）
1. 打开终端，进入项目**根目录 reflash**
2. 进入后端文件夹，安装所有 Python 依赖（自动读取清单安装，无需手动找包），最后运行后端
```
cd backend

pip install -r requirements.txt

python manage.py runserver 0.0.0.0:8000
```
3.数据库配置
修改 backend/crisis_system/settings.py 中的数据库账号、密码、库名，匹配本地数据库。
下面是执行数据库迁移
```
python manage.py migrate
```
4 进入前端，并安装所需东西,最后运行前端
```
cd frontend  
npm install
npm run dev
```
