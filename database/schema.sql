
CREATE DATABASE IF NOT EXISTS crisis_system
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_unicode_ci;

USE crisis_system;

-- 5.1 国家维度表
DROP TABLE IF EXISTS simulation_record;
DROP TABLE IF EXISTS alert_record;
DROP TABLE IF EXISTS alert_config;
DROP TABLE IF EXISTS knowledge_article;
DROP TABLE IF EXISTS crisis_event;
DROP TABLE IF EXISTS interest_rate;
DROP TABLE IF EXISTS market_data;
DROP TABLE IF EXISTS macro_indicator;
DROP TABLE IF EXISTS system_config;
DROP TABLE IF EXISTS country;

CREATE TABLE country (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL COMMENT '国家名称',
    code VARCHAR(10) NOT NULL UNIQUE COMMENT 'ISO代码(CN,US,JP...)',
    region VARCHAR(50) COMMENT '所属区域(北美/欧洲/东亚/东南亚/南美/东欧)',
    wb_code VARCHAR(10) COMMENT '世界银行国家代码',
    flag_emoji VARCHAR(10) COMMENT '国旗emoji'
) COMMENT='国家维度表';

-- 5.2 宏观经济指标表（年度数据）
CREATE TABLE macro_indicator (
    id INT PRIMARY KEY AUTO_INCREMENT,
    country_id INT NOT NULL COMMENT '国家ID',
    indicator_name VARCHAR(50) NOT NULL COMMENT '指标名称(GDP_growth/CPI/unemployment)',
    indicator_code VARCHAR(50) COMMENT '世界银行原始指标代码',
    value DECIMAL(10,4) COMMENT '指标数值',
    record_year INT NOT NULL COMMENT '数据年份',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (country_id) REFERENCES country(id) ON DELETE CASCADE,
    UNIQUE KEY uk_country_indicator_year (country_id, indicator_name, record_year),
    INDEX idx_indicator_year (indicator_name, record_year),
    INDEX idx_country_year (country_id, record_year)
) COMMENT='宏观经济指标表（年度数据，来源：世界银行）';

-- 5.3 金融市场数据表（日度数据）
CREATE TABLE market_data (
    id INT PRIMARY KEY AUTO_INCREMENT,
    country_id INT NOT NULL COMMENT '国家ID',
    data_type VARCHAR(20) NOT NULL COMMENT '数据类型(stock_index/VIX/exchange_rate)',
    symbol VARCHAR(30) COMMENT '雅虎财经交易代码(^GSPC/^VIX/CNY=X)',
    open_price DECIMAL(12,4) COMMENT '开盘价',
    high_price DECIMAL(12,4) COMMENT '最高价',
    low_price DECIMAL(12,4) COMMENT '最低价',
    close_price DECIMAL(12,4) COMMENT '收盘价',
    volume BIGINT COMMENT '成交量',
    record_date DATE NOT NULL COMMENT '交易日期',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (country_id) REFERENCES country(id) ON DELETE CASCADE,
    UNIQUE KEY uk_country_type_date (country_id, data_type, record_date),
    INDEX idx_type_date (data_type, record_date)
) COMMENT='金融市场日度数据表（来源：雅虎财经）';

-- 5.4 利率数据表
CREATE TABLE interest_rate (
    id INT PRIMARY KEY AUTO_INCREMENT,
    country_id INT NOT NULL COMMENT '国家ID（美国为主）',
    rate_type VARCHAR(30) NOT NULL COMMENT '利率类型(10Y/2Y/fed_rate/TED_spread/term_spread)',
    value DECIMAL(8,4) COMMENT '利率值(%)',
    record_date DATE NOT NULL COMMENT '日期',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (country_id) REFERENCES country(id) ON DELETE CASCADE,
    UNIQUE KEY uk_country_rate_date (country_id, rate_type, record_date),
    INDEX idx_rate_date (rate_type, record_date)
) COMMENT='利率与利差数据表（来源：FRED）';

-- 5.5 危机事件表
CREATE TABLE crisis_event (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(200) NOT NULL COMMENT '事件全称',
    short_name VARCHAR(100) COMMENT '简称',
    start_date DATE NOT NULL COMMENT '开始日期',
    end_date DATE NOT NULL COMMENT '结束日期',
    peak_date DATE COMMENT '危机顶峰日期',
    countries_involved JSON COMMENT '涉及国家ID列表',
    trigger_event TEXT COMMENT '触发事件描述',
    description TEXT COMMENT '事件概述',
    cause TEXT COMMENT '成因分析',
    response TEXT COMMENT '应对措施',
    impact TEXT COMMENT '影响范围与程度',
    severity_level INT DEFAULT 1 COMMENT '严重程度(1-5)',
    color_code VARCHAR(20) DEFAULT '#ff4757' COMMENT '展示颜色',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) COMMENT='历史金融危机事件表';

-- 5.6 知识库文章表
CREATE TABLE knowledge_article (
    id INT PRIMARY KEY AUTO_INCREMENT,
    crisis_event_id INT COMMENT '关联危机事件ID（可空）',
    title VARCHAR(200) NOT NULL COMMENT '文章标题',
    summary VARCHAR(500) COMMENT '文章摘要',
    content LONGTEXT COMMENT '富文本内容(HTML格式)',
    cover_image VARCHAR(500) COMMENT '封面图URL',
    bv_code VARCHAR(20) COMMENT 'B站视频BV号（为空则不显示视频区域）',
    article_type VARCHAR(30) DEFAULT 'case_study' COMMENT '文章类型(cause/response/case_study/timeline/lesson)',
    is_published TINYINT DEFAULT 0 COMMENT '是否发布(0=草稿,1=已发布)',
    view_count INT DEFAULT 0 COMMENT '浏览次数',
    sort_order INT DEFAULT 0 COMMENT '排序权重',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (crisis_event_id) REFERENCES crisis_event(id) ON DELETE SET NULL,
    INDEX idx_type_published (article_type, is_published),
    INDEX idx_crisis (crisis_event_id)
) COMMENT='知识库文章表';

-- 5.7 风险预警记录表
CREATE TABLE alert_record (
    id INT PRIMARY KEY AUTO_INCREMENT,
    country_id INT NOT NULL COMMENT '国家ID',
    risk_probability DECIMAL(5,4) COMMENT '危机概率(0-1)',
    risk_level VARCHAR(20) COMMENT '风险等级(low/medium/high/critical)',
    indicator_snapshot JSON COMMENT '触发时各指标快照',
    feature_importance JSON COMMENT '各特征贡献度排序',
    model_version VARCHAR(20) COMMENT '模型版本号',
    alert_date DATE NOT NULL COMMENT '预警日期',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (country_id) REFERENCES country(id) ON DELETE CASCADE,
    INDEX idx_country_date (country_id, alert_date),
    INDEX idx_level (risk_level)
) COMMENT='风险预警记录表';

-- 5.8 预警配置表
CREATE TABLE alert_config (
    id INT PRIMARY KEY AUTO_INCREMENT,
    indicator_name VARCHAR(50) NOT NULL UNIQUE COMMENT '指标名称',
    display_name VARCHAR(100) COMMENT '指标显示名称',
    threshold_high DECIMAL(10,4) COMMENT '高阈值（超过触发预警）',
    threshold_low DECIMAL(10,4) COMMENT '低阈值（低于触发预警）',
    weight DECIMAL(5,4) DEFAULT 1.0 COMMENT '指标在模型中的权重',
    unit VARCHAR(20) COMMENT '单位',
    is_active TINYINT DEFAULT 1 COMMENT '是否启用',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) COMMENT='预警指标配置表';

-- 5.9 模拟推演记录表
CREATE TABLE simulation_record (
    id INT PRIMARY KEY AUTO_INCREMENT,
    base_crisis_id INT COMMENT '基于的历史危机事件ID',
    shock_country_id INT COMMENT '冲击源国家ID',
    input_params JSON COMMENT '用户输入参数',
    output_result JSON COMMENT '推演结果（各国影响数据）',
    propagation_path JSON COMMENT '传播路径数据',
    correlation_matrix JSON COMMENT '使用的相关系数矩阵',
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (base_crisis_id) REFERENCES crisis_event(id) ON DELETE SET NULL,
    FOREIGN KEY (shock_country_id) REFERENCES country(id) ON DELETE SET NULL,
    INDEX idx_create_time (create_time)
) COMMENT='模拟推演记录表';

-- 5.10 系统配置表
CREATE TABLE system_config (
    id INT PRIMARY KEY AUTO_INCREMENT,
    config_key VARCHAR(100) NOT NULL UNIQUE COMMENT '配置键',
    config_value TEXT COMMENT '配置值',
    description VARCHAR(200) COMMENT '配置说明',
    update_time DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) COMMENT='系统配置表';
