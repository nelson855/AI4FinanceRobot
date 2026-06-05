# FinRobot 本地启动与 DeepSeek 配置说明

本文档说明 4 件事：

1. 如何把 DeepSeek API 接到当前项目里
2. 如何在本机启动当前 Web 服务
3. 默认管理员账号密码规则是什么
4. 如何停止当前已经启动的服务

## 1. DeepSeek API 怎么填

当前项目读取的配置文件是：

- `finrobot_equity/core/config/config.ini`

这个仓库的股票/财务数据不是靠大模型提供的，而是靠 FMP API 提供的，所以即使你改成 DeepSeek，也仍然需要：

- `fmp_api_key`
- `openai_api_key`（这里可以换成 DeepSeek API Key）

建议按下面这样填写：

```ini
[API_KEYS]
fmp_api_key = 你的_FMP_API_KEY
openai_api_key = 你的_DeepSeek_API_Key
openai_base_url = https://api.deepseek.com
openai_model = deepseek-v4-flash
adanos_api_key = YOUR_ADANOS_API_KEY
adanos_base_url = https://api.adanos.org
```

说明：

- `openai_api_key`
  这里填 DeepSeek 的 API Key
- `openai_base_url`
  按官方文档填 `https://api.deepseek.com`
- `openai_model`
  推荐先用 `deepseek-v4-flash`
- `fmp_api_key`
  这个仍然必须有，不然项目拿不到财务数据，研报流程跑不起来

如果你想用更高质量模型，也可以改成：

```ini
openai_model = deepseek-v4-pro
```

不建议你直接在当前仓库里改成 `deepseek-reasoner`，原因是这个项目当前代码在请求里固定传了 `temperature=0.7`，而 DeepSeek 官方文档说明 `deepseek-reasoner` 不支持 `temperature` 这类参数，直接切过去有概率报错。

另外，DeepSeek 官方文档已经注明：

- `deepseek-chat`
- `deepseek-reasoner`

这两个旧模型名会在 `2026-07-24` 停用。

如果你现在还想走兼容别名，也可以暂时这样写：

```ini
openai_base_url = https://api.deepseek.com
openai_model = deepseek-chat
```

但从长期看，更推荐直接用 `deepseek-v4-flash`。

## 2. 启动服务

### 推荐方式：使用项目里的 `.venv`

第一次安装依赖：

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-equity.txt
```

启动服务：

```powershell
.\.venv\Scripts\python.exe run_web_app.py --host 127.0.0.1 --port 8001 --no-reload
```

启动后访问：

- `http://127.0.0.1:8001/login`

### 当前这次我实际帮你启动的方式

当前运行中的服务监听在：

- `127.0.0.1:8001`

这次实际跑起来的 Python 进程来自你现有的 Conda 环境：

```powershell
C:\Users\Nelson\anaconda3\envs\py311\python.exe run_web_app.py --host 127.0.0.1 --port 8001 --no-reload
```

后续你自己操作时，建议优先用 `.venv` 方式，环境更独立、更稳定。

## 3. 默认管理员账号密码

代码里的默认管理员邮箱是：

- `admin@finrobot.com`

密码规则不是固定明文，而是两种情况：

1. 如果你在首次启动前设置了环境变量 `FINROBOT_ADMIN_PASSWORD`
   那么管理员密码就是你设置的值
2. 如果你没有设置这个环境变量
   系统会在第一次初始化数据库时自动生成一个随机密码

所以这个项目的“默认密码”并不是固定的 `admin123` 这类值。

### 你当前这次服务的实际情况

- 用户名：`admin@finrobot.com`
- 密码：首次初始化时自动生成的随机密码

因为数据库里只保存哈希值，不保存明文，所以如果启动时没有把随机密码记下来，之后不能从数据库里反推出明文密码。

如果你需要，我可以下一步直接帮你把管理员密码重置成一个你指定的值。

## 4. 如何停止当前已经启动的服务

### 先查当前占用 8001 端口的进程

```powershell
Get-NetTCPConnection -LocalPort 8001 | Select-Object LocalAddress, LocalPort, State, OwningProcess
```

### 按 PID 停止

把上一步查到的 `OwningProcess` 换进去：

```powershell
Stop-Process -Id <PID>
```

### 一条命令按端口停止

```powershell
Stop-Process -Id (Get-NetTCPConnection -LocalPort 8001).OwningProcess
```

## 5. 常见提醒

### 只配 DeepSeek 还不够

这个项目要生成研报，至少还需要：

- DeepSeek API Key
- FMP API Key

只填 DeepSeek，不填 FMP，分析流程会在拉财务数据时失败。

### 当前服务能打开页面，不代表能生成研报

页面能打开，只说明 Web 服务本身启动成功。
真正点击生成报告时，还会依赖：

- `config.ini` 里的 API Key
- 外网访问能力
- FMP 返回的公司财务数据

### 如果你准备长期使用

建议你后面固定使用这套组合：

```ini
openai_api_key = 你的_DeepSeek_Key
openai_base_url = https://api.deepseek.com
openai_model = deepseek-v4-flash
```

这样最符合当前仓库的 OpenAI 兼容调用方式。







```
python finrobot_equity\core\src\generate_financial_analysis.py --company-ticker META --company-name "META" --config-file finrobot_equity\core\config\config.ini --output-dir finrobot_equity\core\output\META\analysis --generate-text-sections

python finrobot_equity/core/src/generate_financial_analysis.py --company-ticker META --company-name "META" --config-file finrobot_equity/core/config/config.ini --peer-tickers AMD INTC --generate-text-sections


python finrobot_equity\core\src\generate_pdf_report.py --company-ticker 002594.SZ --company-name "BYD Company Limited" --analysis-dir finrobot_equity\core\output\META\analysis --output-dir finrobot_equity\core\output\META\report --config-file finrobot_equity\core\config\config.ini


python finrobot_equity/core/src/create_equity_report.py --company-ticker NVDA --company-name "NVIDIA Corporation" --analysis-csv output/NVDA/analysis/financial_metrics_and_forecasts.csv --ratios-csv output/NVDA/analysis/ratios_raw_data.csv --config-file finrobot_equity/core/config/config.ini
```

