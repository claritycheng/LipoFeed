# LipoFeed 5.0

**单药脂质体的配方设计、批次比较与双语实验报告**

LipoFeed is a local-first research tool for planning single-drug liposome formulations, comparing experimental batches, and reviewing AI-assisted interpretations. The included examples are simulated.

[下载项目 ZIP](https://github.com/claritycheng/LipoFeed/archive/refs/heads/main.zip) · [查看模拟报告](docs/report.png) · [验证说明](#验证与局限)

![脂质数据库与计算构象](docs/library.png)

## 先看一个问题

制备后包封率高，能否说明药物在储存中保留得更好？这两个指标的分母不同。示例在 0、24、72 小时记录总药量和游离量，分别观察当前包封率与相对初始值的保留率。

1. 解压下载的 ZIP，在 Chrome 或 Edge 中打开 **LipoFeed.html**。无需安装软件或填写密钥。
2. 在 **配方设计** 中把胆固醇从 30 mol% 调到 20 mol%，观察固定总膜组分物质的量时各组分的质量变化。
3. 在 **结果与报告 → 预览模拟数据** 中比较两个批次，切换中英文，导出 CSV、独立 HTML 或打印为 PDF。

![两批模拟样本的包封率与保留率](docs/report.png)

## 计算口径

| 指标 | 计算方式 |
|---|---|
| 药物投料质量分数 | 药物投料质量 ÷（药物投料质量 + 全部膜组分投料质量） |
| 回收率 | 回收总量 ÷ 实际投药量 |
| 包封率 EE | （回收总量 − 游离量）÷ 回收总量 |
| 保留率 | 当前包封量 ÷ 同批次 0 h 包封量 |

所有质量需换算至可比的整批基准。缺少有效的同批基线时，保留率留空。初始投料反推使用假设得率，真实处方需重新测定。

## 可选 AI 分析

使用 Python 3.10 或更高版本，在项目目录运行以下命令。服务只依赖 Python 标准库。

~~~sh
python LipoFeed.py
~~~

访问 http://127.0.0.1:17961/ ，在 **结果与报告** 中选择 OpenAI、DeepSeek 或阿里云百炼（北京工作空间），填写自己的 API Key，选择支持对话的模型。用完后清除密钥，在终端按 Ctrl+C 停止服务。

- 本地报告可独立生成。启用外部模型前，先预览发送内容并确认授权。即使去除名称，配方比例与实验读数也可能涉及保密信息。服务商可能计费。
- 批次存放在浏览器本地。离线文件和本机服务的存储分开，请通过 JSON 备份迁移。只读与锁定用于防止误改，不提供账户隔离。
- 分子信息来自 [PubChem](https://pubchem.ncbi.nlm.nih.gov/)，三维构象由 RDKit 计算，仅供示意。文献检索使用 [Europe PMC](https://europepmc.org/)。请核对试剂盐型、纯度和供应商标示分子量。
- 页面内嵌 Manrope 字体，许可见 [SIL OFL](docs/Manrope-OFL.txt)。

## 验证与局限

在已安装 Chrome、Node.js、npm 和 Python 的环境中，于仓库根目录运行以下命令。测试使用模拟服务，不需要付费密钥或外部模型。先关闭占用 17961 端口的本地服务。

~~~sh
npm install --no-save --no-package-lock playwright
python tests/check.py
~~~

测试记录写入本地 tests/observations.json。浏览器测试脚本见 [check.cjs](tests/check.cjs)，模拟响应见 [check.py](tests/check.py)。

| 复核场景 | 可复核的结果 |
|---|---|
| 默认配方 | 脂质总质量 31.5405 mg。目标包封量 1.2 mg，回收率 80%，EE 75%，需投料 2 mg，即 10 mg/mL 母液 200 µL。 |
| 异常输入 | 拦截空目标和预计回收率超过 100% 的输入。游离量超过回收总量时拒绝保存。 |
| 单位误填 | 把 1200 µg 当成 1200 mg 会触发此例的体积超限警告。软件不能推断用户原来使用的单位。 |
| 错误推断 | 模拟接口故意返回未经证实的因果结论。程序支持人工更正，改变所选数据会取消原草稿。系统无法自动判断因果推断是否成立。 |

两个模拟批次的 72 h 保留率为 77.50% 和 68.10%。每种处方只有一批，无法据此判定胆固醇比例的因果效应。未使用真实实验数据验证该示例，也未用付费模型评估生成质量。
