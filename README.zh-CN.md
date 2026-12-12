# Hillstrom 邮件营销实验 —— 因果效应估计与业务决策分析

[English](README.md) · 简体中文（本文件）

本项目是对公开数据集 **MineThatData E-Mail Analytics And Data Mining Challenge**（Kevin Hillstrom，2008）的
可复现再分析：基于 64,000 名客户的三臂随机邮件实验，按意向性治疗（ITT）口径估计处理效应，并覆盖假设检验、
Bootstrap 不确定性、前瞻性功效规划、探索性处理效应异质性与基于利润的决策规则。

这是一次**对历史公开实验的再分析**。项目没有开展新实验、没有真实投放邮件、也没有训练机器学习模型。
下文所有数字都由本仓库的 Notebook 实际运行产生，可按「复现步骤」重新生成。

---

## 1. 业务问题

零售商可以选择发送男装邮件、女装邮件，或者不发。营销团队真正关心的是：

1. **发邮件比不发更好吗？** 在访问率、转化率和人均消费上分别好多少？
2. **哪封邮件更好？** 男装邮件相对女装邮件是否值得它的成本？
3. **对谁更有效？** 新客户与老客户、不同获客渠道的效应是否不同？
4. **划算吗？** 在合理的贡献利润率与单封邮件成本下，增量利润是否仍为正？
5. **下一轮实验要多大？** 要检测一个现实可行的提升，两臂实验每组需要多少样本？

“预测谁会买”与“估计邮件造成了什么”是两件事。本项目的全部结论都建立在对**随机分配**的因果解释之上，
而不是购买倾向模型。

## 2. 数据与实验设计

| 项目 | 内容 |
|---|---|
| 来源 | MineThatData E-Mail Analytics And Data Mining Challenge，2008-03-20 发布 |
| 分析单元 | 过去 12 个月内有过购买的 64,000 名客户 |
| 随机分配 | 1/3 男装邮件、1/3 女装邮件、1/3 不发送 |
| 观察窗口 | 邮件发送后 14 天 |
| 实际分组 | `No E-Mail` 21,306 · `Mens E-Mail` 21,307 · `Womens E-Mail` 21,387 |
| 数据文件 | `data/hillstrom.csv`，64,000 × 12，SHA-256 `0E5893329D8B93CEFECC571777672028290AB69865718020C78C7284F291AECE` |

本地文件与 2008 年官方下载文件**逐字节一致**（已校验哈希）。字段含义、数据质量事实与许可立场见
[`data/README.md`](data/README.md)；原始 CSV **不随仓库分发**。

12 个字段：8 个处理前协变量（`recency`、`history_segment`、`history`、`mens`、`womens`、`zip_code`、
`newbie`、`channel`）、1 个处理分配字段（`segment`）与 3 个处理后结果（`visit`、`conversion`、`spend`）。
`mens`/`womens` 表示历史购买的商品类别，不代表客户性别。

## 3. 分析框架

```mermaid
flowchart LR
    A[数据契约<br/>64,000 x 12] --> B[随机化诊断<br/>SRM 卡方、SMD、Love Plot]
    B --> C[ITT 效应<br/>3 组比较 x 3 个结果]
    C --> D[统计推断<br/>Z / Welch、95% CI、Bonferroni 与 Holm]
    C --> E[Bootstrap<br/>仅 spend，5,000 次]
    C --> F[前瞻性设计<br/>功效、样本量、MDE]
    C --> G[探索性 HTE<br/>newbie、channel，12 项交互检验]
    C --> H[业务决策<br/>利润率、成本、利润 CI、策略]
```

比较方向固定为 **Mens − No**、**Womens − No**、**Mens − Womens**；结果固定为 `visit`、`conversion`
（概率差，报告时换算为百分点）与 `spend`（美元/客户），共 9 项检验，作为同一个既有检验家族做多重校正。

估计方法刻意保持简单可审查：独立组均值差、非合并方差标准误、逐项 95% 正态近似区间；二元结果用 pooled
两比例 Z 检验，`spend` 用 Welch t 检验；多重检验以 Holm 为主要口径（同时展示 Bonferroni）。Notebook 内
还做了库函数交叉验证（statsmodels 的 `proportions_ztest`、`multipletests`，SciPy 的 `ttest_ind`）。

## 4. 随机化诊断 —— 没有异常，但不等于证明

- 样本比例失配（SRM）：每组预期 21,333.33，χ² = 0.202531，df = 2，p = 0.903693，无 SRM 证据。
- 处理前平衡：18 个编码特征 × 3 组两两比较 = 54 个标准化均值差，**最大 |SMD| = 0.016899**，
  达到 0.1 诊断阈值的特征数为 0。

![协变量平衡](figures/covariate_balance.png)

SRM 的 p 值很大、协变量平衡，只能说明数据**与成功的随机化相容**，不能证明随机化一定正确，也不能验证
一致性、无干扰、无未观测混杂等识别假设。

## 5. 总体效应（ITT）

二元效应为概率差（换算为百分点），`spend` 为美元/客户。区间是**逐项 95% 置信区间，不是同时区间**。

| 比较 | 结果 | 效应 | 95% CI | 相对提升 | p（未校正） |
|---|---|---:|---|---:|---:|
| Mens − No | visit | +7.66 pp | [6.995, 8.323] | +72.14% | 5.7e-112 |
| Mens − No | conversion | +0.681 pp | [0.500, 0.861] | +118.84% | 1.5e-13 |
| Mens − No | spend | +$0.7698 | [$0.4851, $1.0545] | +117.93% | 1.2e-07 |
| Womens − No | visit | +4.52 pp | [3.889, 5.157] | +42.61% | 3.2e-44 |
| Womens − No | conversion | +0.311 pp | [0.150, 0.472] | +54.33% | 1.6e-04 |
| Womens − No | spend | +$0.4244 | [$0.1690, $0.6799] | +65.02% | 1.1e-03 |
| Mens − Womens | visit | +3.14 pp | [2.429, 3.843] | +17.16% | 3.8e-18 |
| Mens − Womens | conversion | +0.369 pp | [0.174, 0.564] | +29.48% | 2.1e-04 |
| Mens − Womens | spend | +$0.3454 | [$0.0326, $0.6583] | +24.28% | 3.0e-02 |

换算到每 1,000 名客户，男装邮件相对不发邮件约对应 **+76.6 名访问客户、+6.8 名转化客户与 +$769.83**
的两周消费额。这些是分配变量的 ITT 效应，不是对任何个体的保证，也不是利润。

![处理效应](figures/treatment_effects.png)

**多重检验**：未校正 9/9 拒绝；Bonferroni 8/9（Mens − Womens 的 spend，p = 0.0305 校正后为 0.2742 不再显著）；
Holm 9/9。Holm 只对这九项组成的家族控制族错误率（FWER），不会把九个逐项区间变成同时区间。

**Bootstrap 佐证（仅 spend，组内有放回 5,000 次，seed = 42）**

| 比较 | Bootstrap 均值 | Bootstrap SE | 百分位 95% CI | SE 比（Bootstrap/解析） |
|---|---:|---:|---|---:|
| Mens − No | 0.771365 | 0.144416 | [0.495660, 1.057765] | 0.9943 |
| Womens − No | 0.427248 | 0.130774 | [0.171171, 0.688195] | 1.0034 |
| Mens − Womens | 0.344116 | 0.158756 | [0.033223, 0.657971] | 0.9946 |

三个百分位区间都不含零，与解析区间结论一致。Bootstrap 在三次比较中复用同一批组均值，
因此 Mens − No − (Womens − No) = Mens − Womens 的代数关系精确成立。约 0.001–0.003 的 Bootstrap 偏差
属于 B = 5,000 下的模拟误差，不构成已验证的偏差校正。

![Bootstrap 分布](figures/bootstrap_distribution.png)

## 6. 前瞻性实验设计

以观测到的对照组转化率 p₀ = 122 / 21,306 = 0.0057261、目标绝对提升 0.2 pp、α = 0.05、功效 80%
（两组等分配的两比例 Z 检验，正态近似）为前提：

| 指标 | 结果 |
|---|---:|
| 每组所需样本量 | 26,218 |
| 两组总样本量 | 52,436 |
| 历史每组 21,306 时的功效 | 71.42% |
| 每组 21,306 时的 MDE | 0.2238 pp（基准率的 39.08%） |
| n = 26,217 / 26,218 时的功效 | 0.7999950 / 0.8000099 |
| Bonferroni α = 0.05/9 时每组 n | 43,641（总计 87,282） |
| Spend 规划（提升 $0.25 / $0.50 / $1.00） | 每组 56,449 / 14,113 / 3,529 |

历史实验对观测到的效应有充足功效，但对 0.2 pp 的提升只有约 71% 功效。Bonferroni 那一行是**单项检验的
保守规划阈值**，不代表九项家族的联合功效达到 80%。Spend 部分是大样本正态近似，不是 Welch 精确功效。

![功效曲线](figures/power_curves.png)

## 7. 异质性 —— 仅作探索

只使用两个处理前变量分组：`newbie`（老客户 / 新客户）与 `channel`。子群体效应表分别为 18 行与 27 行。
异质性检验家族共 12 项（`newbie` 3 项、`channel` 9 项），全部针对 Mens − No，统一做 Holm 校正。

| 结果 | 老客户 CATE | 新客户 CATE | 新 − 老 | SE | p |
|---|---:|---:|---:|---:|---:|
| visit | 7.783 pp | 7.531 pp | −0.253 pp | 0.675 pp | 0.708 |
| conversion | 0.621 pp | 0.740 pp | +0.119 pp | 0.184 pp | 0.519 |
| spend | $0.5780 | $0.9600 | +$0.3821 | $0.2907 | 0.189 |

按渠道的 Mens − No spend CATE：Multichannel $1.2091、Phone $0.5641、Web $0.8504。

**12 项交互检验全部不显著**：未校正 0/12，Holm 后 0/12（最小原始 p ≈ 0.1537，Holm 校正后全部为 1.0）。
正确的解读是「在这两个分组变量下，本数据没有提供异质性的证据」，而不是「效应相同」，更不是
「新客户是被证实的投放对象」。

![异质性效应](figures/heterogeneous_effects.png)

子群体间检验比较的是 **CATE 之差**，用不重叠组的近似独立标准误，而不是分别看两组显著性。`visit`、
`conversion`、`spend` 等处理后变量被禁止用于分组，以免在对中介/对撞变量条件下做比较。

## 8. 经济性与决策规则

以下为业务假设（并非从数据估计）：贡献利润率 m = 30%，不发邮件成本 $0.00，两封邮件成本均为
$0.10/客户；高成本情景取 $0.20。人均增量利润 = m × Spend ATE − 增量成本；ROI = 净利润 /（为正的）增量成本。

| 比较 | 增量成本 | 增量净利润 | 利润 SE | 95% 利润 CI | 盈亏平衡成本 | ROI |
|---|---:|---:|---:|---|---:|---:|
| Mens − No | $0.10 | $0.130948 | $0.043574 | [0.045545, 0.216352] | $0.230948 | 1.3095 |
| Womens − No | $0.10 | $0.027324 | $0.039100 | [−0.049311, 0.103958] | $0.127324 | 0.2732 |
| Mens − Womens | $0.00 | $0.103624 | $0.047885 | [0.009771, 0.197478] | $0.103624 | 不适用 |

在 $0.10 成本下，男装邮件约带来 **$0.13/客户** 的估计增量利润，逐项区间全部为正；女装邮件的区间包含零。
按 10,000 名客户放大约为 **$1,309 的估计利润**，不是已经实现的利润；ROI = 1.3095 表示在假设利润率下
相对邮件成本的回报是 131%，不是企业整体回报率 130.95%。

![利润敏感性](figures/profit_sensitivity.png)

同一假设下的子群体利润：老客户 Mens +$0.0734、Womens −$0.0658；新客户 Mens +$0.1880、Womens +$0.1197。

候选策略（参照组为不发邮件）：

| 情景 | 老客户 | 新客户 |
|---|---|---|
| $0.10 成本，ExpectedProfit | Mens | Mens |
| $0.10 成本，Conservative（利润 CI 下界 > 0） | 不发 | Mens |
| $0.20 成本，ExpectedProfit | 不发 | Mens |

按子群体占比（老客户 0.49775、新客户 0.50225）加权，ExpectedProfit 策略的**样本内 plug-in 价值**为
**$0.130956/客户**。它与总体 Mens − No 的净利润 $0.130948 在四舍五入精度上相同：基准情景下这套
「分群策略」与「统一发送男装邮件」是**同一个行动**。该数字是样本内 plug-in 估计，不是经过独立验证的
增量收益，也不能据此宣称分群提高了利润。

## 9. 局限

- **内部效度**依赖随机分配、一致性、无干扰与无差异流失；平衡性检查是诊断，不是证明。
- **外部效度**：单一零售商、单一 14 天窗口、2008 年的目录邮购时代行为，今天的渠道结构与投递环境不同。
- **结果测量**：`visit`、`conversion` 是低频二元变量；`spend` 高度零膨胀且右偏，因此同时报告 Welch 与
  Bootstrap 区间，而不是只依赖正态近似。
- **无客户标识**：6,562 行完全相同却无法去重，保留全部样本并视为不同客户。
- **经济参数是假设**：30% 利润率与 $0.10 成本决定利润排序；敏感性与热力图给出结论翻转的边界。
- **选择导致的乐观偏差**：子群体策略在同一批数据上被选出又被评价（样本内 plug-in），看起来最大的
  CATE 并不是被证实的客群。Holm 控制的是指定家族的 FWER，无法消除「挑最大效应再当作策略价值」的乐观偏差。

## 10. 下一轮实验建议

在收集数据**之前**固定候选策略，另做一次真正独立的随机实验，比较（1）不发邮件、（2）统一发送男装邮件、
（3）预先设定的分群策略，并按业务关心的真实成本下的利润差做功效设计。不要继续在同一份数据上搜索更好的
客群再宣布验证成功。第 6 节的两臂转化率样本量不能直接套用于这类三臂策略实验。

## 11. 目录结构

```text
hillstrom-ab-testing/
├── README.md                 # 英文入口
├── README.zh-CN.md           # 中文完整版（本文件）
├── pyproject.toml            # 包信息与依赖
├── requirements-lock.txt     # 本次交付验证过的精确版本
├── .gitignore
├── data/
│   ├── README.md             # 来源、字段、哈希、许可
│   └── hillstrom.csv         # 仅本地保留，不分发
├── notebooks/
│   ├── 01_experiment_overview.ipynb   # 数据契约、随机化模拟、SRM、SMD、Love Plot
│   ├── 02_treatment_effects.ipynb     # 9 项 ITT 效应、CI、Z/Welch、Bonferroni/Holm、Bootstrap
│   ├── 03_experiment_design.ipynb     # 前瞻性功效、样本量、MDE、Spend 规划
│   ├── 04_heterogeneity.ipynb         # newbie/channel CATE、12 项交互检验、Holm
│   └── 05_business_decision.ipynb     # 利润、ROI、敏感性、热力图、候选策略
├── src/hillstrom/
│   ├── config.py         # 固定列、分组与比较方向
│   ├── data.py           # 数据加载与契约校验
│   ├── effects.py        # 分组汇总与两两效应
│   ├── inference.py      # CI、Z 检验、Welch t、Bonferroni/Holm
│   ├── bootstrap.py      # 组内 Bootstrap 的 spend 效应
│   ├── power.py          # 功效、所需样本量、MDE（比例与均值）
│   ├── heterogeneity.py  # 子群体 CATE 与交互检验
│   └── business.py       # 利润换算与策略选择
├── tests/                # 33 项单元测试（5 个文件）
├── figures/              # 六张核心图 + 利润/成本热力图
└── docs/
    ├── project_report.md              # 完整研究与业务报告
    └── delivery_acceptance_report.md  # A01–A12 验收证据
```

## 复现步骤

环境要求：Python ≥ 3.10（本次在 Windows 11 + Python 3.14.6 验证）。精确版本见 `requirements-lock.txt`，
`pyproject.toml` 声明同样的依赖但不锁版本。

```powershell
# 1. 准备数据（仓库不分发原始 CSV），放到 data/hillstrom.csv
#    官方文件：
#    http://www.minethatdata.com/Kevin_Hillstrom_MineThatData_E-MailAnalytics_DataMiningChallenge_2008.03.20.csv

# 2. 创建隔离环境
python -m venv .venv
$py = (Resolve-Path '.venv/Scripts/python.exe').Path
& $py -m pip install --upgrade pip
& $py -m pip install -e ".[dev]"

# 3. 运行测试（应为 33 项通过）
& $py -m pytest tests/ -q

# 4. 注册内核并从干净内核执行全部 Notebook
& $py -m ipykernel install --user --name hillstrom --display-name "Python (hillstrom)"
Push-Location notebooks
foreach ($nb in @('01_experiment_overview','02_treatment_effects','03_experiment_design','04_heterogeneity','05_business_decision')) {
    & $py -m jupyter nbconvert --to notebook --execute "$nb.ipynb" `
        --ExecutePreprocessor.kernel_name=hillstrom --ExecutePreprocessor.timeout=600 --output "$nb.ipynb"
}
Pop-Location
```

也可以在 JupyterLab / VS Code 中逐个打开 Notebook，选择该环境的内核后使用 *Restart Kernel and Run All*。
五个 Notebook 均可独立运行：统一以 `notebooks/` 为工作目录读取 `../data/hillstrom.csv`，并把图片写入
`../figures/`。

改用锁定文件安装：

```powershell
& $py -m pip install -r requirements-lock.txt
& $py -m pip install -e . --no-deps
```

`requirements-lock.txt` 是 Windows + Python 3.14 的 `pip freeze` 快照，并已在另一个干净环境中按该文件安装验证
（`pip check` 无冲突，33 项测试通过）。在其他平台或 Python 版本上，建议使用 `pip install -e ".[dev]"`，
得到的版本等价但不保证逐字节相同。

## 测试

```text
$ python -m pytest tests/ -v
33 passed in 2.59s
```

| 文件 | 用例数 | 覆盖内容 |
|---|---:|---|
| `test_inference.py` | 11 | 两比例 Z、Welch t、非法输入、Bonferroni、Holm 顺序恢复 |
| `test_bootstrap.py` | 6 | 常数样本、随机种子复现、非法样本、三个比较的代数一致性 |
| `test_power.py` | 5 | 零效应下的功效、样本量单调性、最小整数 n、MDE 反解、均值样本量比例 |
| `test_heterogeneity.py` | 4 | 子群体 ATE / 18 行、交互差值与 SE、拒绝处理后变量、拒绝同组比较 |
| `test_business.py` | 7 | 增量利润、SE/CI、ROI、零增量成本、策略选择、保守规则、多处理选择 |

验证环境（2026-12-12）：Python 3.14.6、NumPy 2.5.5、pandas 3.1.2、SciPy 1.18.1、statsmodels 0.15.0、
pytest 9.2.0。完整证据（含 Notebook 执行记录与数值核对表）见
[`docs/delivery_acceptance_report.md`](docs/delivery_acceptance_report.md)。

## 数据来源、引用与许可

- 数据集：Kevin Hillstrom，*The MineThatData E-Mail Analytics And Data Mining Challenge*（2008-03-20）。
  <https://blog.minethatdata.com/2008/03/minethatdata-e-mail-analytics-and-data.html>
- 文件：`Kevin_Hillstrom_MineThatData_E-MailAnalytics_DataMiningChallenge_2008.03.20.csv`（同一站点）。
- 使用并交叉验证的方法库：`statsmodels.stats.proportion.power_proportions_2indep`、
  `statsmodels.stats.proportion.proportions_ztest`、`statsmodels.stats.multitest.multipletests`、
  `scipy.stats.ttest_ind`、`scipy.optimize.brentq`。
- 原始发布页**没有**明确的数据许可声明，因此原始 CSV 不在本仓库分发，详见
  [`data/README.md`](data/README.md)。代码许可属于另一项独立决定，本 README 不授予任何代码许可。

完整研究报告：[`docs/project_report.md`](docs/project_report.md)。
