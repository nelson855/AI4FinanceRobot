# FinRobot 数据路径与数据流

## 数据路径概览

FinRobot 项目涉及多种数据源和数据处理流程，以下是主要的数据路径：

### 1. 配置文件路径

#### API 密钥配置
```
finrobot_equity/core/config/config.ini
```
**用途**：存储各种 API 密钥
- `fmp_api_key` - Financial Modeling Prep API 密钥
- `openai_api_key` - OpenAI API 密钥
- `adanos_api_key` - Adanos API 密钥（可选）

#### 项目配置
```
configs/save_config_forecaster.json
experiments/quantitative_investment_group_config.json
```
**用途**：存储 Agent 和工作流程配置

### 2. 输入数据路径

#### SEC 文件数据
```
output/SEC_EDGAR_FILINGS_MD/{ticker}-{year}/
```
**数据来源**：
- SEC EDGAR 数据库
- 通过 `sec_utils.py` 下载
- 支持的文件类型：10-K, 10-Q

**处理流程**：
1. HTML 格式下载
2. PDF 转换（可选）
3. Markdown 格式转换
4. 结构化数据提取

#### 财报电话会议数据
```
output/earnings_calls/{ticker}/{year}/
```
**数据来源**：
- 财报电话会议录音
- 通过 `earnings_calls_src` 模块处理
- 包含发言人信息和对话内容

#### 市场数据
```
实时数据流（通过 API）
- FinnHub API
- FMP API
- Yahoo Finance API
```

### 3. 输出数据路径

#### 财务分析输出
```
output/{ticker}/analysis/
├── financial_metrics_and_forecasts.csv    # 财务指标和预测
├── ratios_raw_data.csv                    # 比率原始数据
├── peer_ev_ebitda_comparison.csv          # 同行 EV/EBITDA 比较
├── tagline.txt                            # 投资标语
├── company_overview.txt                   # 公司概览
├── investment_overview.txt                # 投资概览
├── valuation_overview.txt                 # 估值概览
├── risks.txt                              # 风险分析
├── competitor_analysis.txt                # 竞争对手分析
├── major_takeaways.txt                    # 主要要点
└── news_summary.txt                       # 新闻摘要
```

#### 报告输出
```
output/{ticker}/reports/
├── {ticker}_Equity_Research_Report.html   # HTML 格式报告
└── {ticker}_Equity_Research_Report.pdf    # PDF 格式报告
```

#### Web 应用数据
```
finrobot_equity/web_app/data/
├── database.db                            # SQLite 数据库
├── uploads/                               # 用户上传文件
└── cache/                                 # 缓存数据
```

### 4. 临时数据路径

```
coding/                                    # 代码执行临时目录
cache/                                     # API 响应缓存
logs/                                      # 日志文件
```

## 主要数据流

### 1. 财务分析数据流

```
用户输入（股票代码）
    ↓
配置加载（config.ini）
    ↓
API 密钥验证
    ↓
数据获取阶段
    ├→ FMP API：财务报表数据
    ├→ FinnHub API：公司基本信息
    ├→ Yahoo Finance：历史价格数据
    └→ SEC API：官方文件
    ↓
数据处理阶段
    ├→ 财务指标计算
    ├→ 增长率分析
    ├→ 同行比较
    └→ 预测模型
    ↓
AI 分析阶段
    ├→ 公司概览 Agent
    ├→ 投资概览 Agent
    ├→ 估值分析 Agent
    ├→ 风险评估 Agent
    └→ 竞争对手分析 Agent
    ↓
文本生成
    ↓
CSV 文件输出
    ↓
HTML 报告生成
    ↓
PDF 报告生成（可选）
```

### 2. SEC 文件处理数据流

```
股票代码 + 年份
    ↓
SEC 文件下载
    ├→ 10-K 年度报告
    └→ 10-Q 季度报告
    ↓
文件格式转换
    ├→ HTML → PDF（可选）
    └→ HTML → Markdown
    ↓
文本提取和清理
    ↓
结构化数据提取
    ├→ 财务数据
    ├→ 管理层讨论
    └→ 风险因素
    ↓
Markdown 文件输出
```

### 3. Web 应用数据流

```
用户请求
    ↓
认证验证
    ├→ 本地认证
    └→ GitHub OAuth
    ↓
参数验证
    ↓
任务队列
    ↓
分析执行
    ├→ 数据获取
    ├→ AI 分析
    └→ 报告生成
    ↓
数据库存储
    ↓
结果返回
    ↓
前端展示
```

### 4. Agent 协作数据流

```
用户任务
    ↓
任务分解
    ↓
Agent 分配
    ├→ 数据收集 Agent
    ├→ 分析 Agent
    ├→ 写作 Agent
    └── 审核 Agent
    ↓
并行处理
    ↓
结果汇总
    ↓
质量检查
    ↓
最终输出
```

## 数据格式说明

### 输入数据格式

#### API 响应格式
```json
{
  "symbol": "AAPL",
  "price": 150.25,
  "change": 2.5,
  "changePercent": 1.69,
  "timestamp": "2024-01-15T10:30:00Z"
}
```

#### SEC 文件格式
- 原始：HTML/XML
- 处理后：Markdown
- 结构化：JSON

### 输出数据格式

#### CSV 格式
```csv
ticker,metric,value,year,forecast
AAPL,revenue,365817000000,2023,380000000000
AAPL,net_income,93736000000,2023,98000000000
```

#### JSON 格式
```json
{
  "company": {
    "ticker": "AAPL",
    "name": "Apple Inc.",
    "sector": "Technology"
  },
  "analysis": {
    "valuation": {
      "pe_ratio": 28.5,
      "ev_ebitda": 22.3
    },
    "growth": {
      "revenue_growth": 8.5,
      "earnings_growth": 12.3
    }
  }
}
```

#### HTML 报告格式
- 多页面专业报告
- 包含交互式图表
- 响应式设计

#### PDF 报告格式
- 高质量打印格式
- 专业排版
- 包含图表和表格

## 数据缓存策略

### API 响应缓存
```
cache/api_responses/
├── finnhub/
├── fmp/
└── yahoo/
```
**缓存策略**：
- 基于时间的过期
- 基于参数的键值存储
- 自动清理机制

### 计算结果缓存
```
cache/computations/
├── financial_metrics/
├── forecasts/
└── charts/
```
**缓存策略**：
- 基于输入参数的哈希键
- 手动清除选项
- 磁盘缓存

## 数据安全与隐私

### 敏感数据处理
- API 密钥加密存储
- 用户数据隔离
- 安全的文件权限

### 数据备份
- 定期数据库备份
- 重要报告归档
- 配置文件版本控制

## 数据清理与维护

### 自动清理
- 临时文件自动删除
- 缓存定期清理
- 日志文件轮转

### 手动清理
```bash
# 清理缓存
python -m finrobot.utils.clean_cache

# 清理临时文件
python -m finrobot.utils.clean_temp

# 清理旧报告
python -m finrobot.utils.clean_old_reports --days 30
```

## 性能优化

### 数据加载优化
- 懒加载机制
- 批量处理
- 异步 I/O

### 缓存优化
- 多级缓存
- 预加载策略
- 智能失效

### 存储优化
- 数据压缩
- 索引优化
- 分区存储

## 监控与日志

### 数据流监控
- API 调用统计
- 数据处理时间
- 错误率监控

### 日志记录
```
logs/
├── data_pipeline.log
├── api_calls.log
├── errors.log
└── performance.log
```

## 故障恢复

### 数据备份恢复
- 自动备份机制
- 快速恢复流程
- 数据一致性检查

### 错误处理
- 重试机制
- 降级策略
- 用户通知

## 扩展性考虑

### 新数据源集成
- 标准化接口
- 配置驱动
- 插件架构

### 数据格式扩展
- 支持新格式
- 向后兼容
- 迁移工具