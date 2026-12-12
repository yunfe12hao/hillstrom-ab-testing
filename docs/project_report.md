# Hillstrom 邮件实验再分析 —— 研究与业务报告

**Hillstrom Email Marketing Experiment: Causal Effects, Uncertainty and a Profit-Based Decision Rule**

- 数据：Kevin Hillstrom / MineThatData E-Mail Analytics And Data Mining Challenge（2008-03-20），64,000 客户，三臂随机分配，14 天观察窗。
- 代码：`src/hillstrom/`；证据：`notebooks/01`–`05`、`figures/`、`docs/delivery_acceptance_report.md`。
- 报告日期：2026-12-12。

---

## Executive Summary

This report re-analyses a public 2008 randomized e-mail experiment (64,000 customers, three arms: men's e-mail,
women's e-mail, no e-mail). Under random assignment, the men's e-mail raises the visit rate by 7.66 pp
(95% CI 6.995–8.323), the conversion rate by 0.681 pp (0.500–0.861) and two-week spend by $0.7698 per customer
(0.4851–1.0545) relative to no e-mail; all nine pre-specified comparisons reject at α = 0.05 and all nine survive
Holm correction (eight survive the stricter Bonferroni correction). A within-arm bootstrap of spend reproduces the
analytic standard errors to within 0.7%. Twelve exploratory interaction tests on pre-treatment subgroups
(`newbie`, `channel`) find no evidence of heterogeneity. Under an assumed 30% contribution margin and $0.10 e-mail
cost, the men's e-mail yields an estimated $0.1309 incremental profit per customer with a per-estimate 95% interval
of 0.0455–0.2164, and a profit-based rule selects it in the base case for every customer — which means the
"segmented" policy is identical to mailing everyone the men's e-mail, not an improvement over it. All economic
inputs are assumptions; the strategy value is an in-sample plug-in estimate, not a validated uplift. A future
independent experiment should pre-commit candidate policies and be powered on profit, not on a re-search of this
dataset.

---

## RQ1 —— 实验有效性：数据质量、SRM 与平衡

**数据质量。** 文件为 64,000 行 × 12 列，SHA-256 与 2008 年官方下载一致；缺失值 0；非法处理标签 0；
`visit`/`conversion` 非 0/1 值 0；`spend` 非有限值或负值 0。全列完全相同的重复行 6,562 行。

**为什么不删重复行。** 数据没有客户 ID。12 个字段里只有协变量、分配与两周结果，没有时间戳或订单号，
所以"完全相同"只能说明两名客户在所有这些维度上一致，不能证明是同一名客户被重复录入。删除会改变各组
样本量、改变 SRM 检验的观测频数，也会在没有证据的情况下改动原数据。因此保留全部 64,000 行，并把这一口径
写进 `data/README.md`，让审阅者知道"6,562"是描述性事实而不是清洗失败。

**SRM。** 三臂 1:1:1，每组预期 21,333.3333。观测 21,306 / 21,307 / 21,387，卡方统计量 0.202531，df = 2，
p = 0.903693。手算的 χ² 与 `scipy.stats.chisquare` 在 Notebook 内做了 `np.isclose` 断言，两者一致。

**协变量平衡。** 8 个协变量中 3 个类别变量 one-hot 后共 18 个编码特征，三组两两比较 → 54 条 SMD。
SMD 用样本方差（ddof = 1）的合并标准差作分母；|SMD| ≥ 0.1 只作为诊断阈值。实测最大 |SMD| = 0.016899，
超过阈值的特征数 0。

**证据等级。** SRM 与平衡性只能说明数据*与*成功随机化相容。它们不是随机化正确的证明，也不检验一致性
（consistency）、无干扰（no interference）、无未观测混杂等识别假设。这些假设是 ITT 解释成立的前提条件。

## RQ2 —— 总体效应：三种比较的 ATE、相对提升与量纲

**估计目标。** 处理分配（`segment`）的平均效应，即 ITT；不是"实际收到并打开邮件"的效应。原始实验没有
打开/退订记录，因此无法区分"没收到"与"收到没打开"。

**效应与单位。** 二元结果的 ATE 是概率差；报告时乘 100 换算为百分点（pp）。相对提升以参照组均值为分母，
因此 pp 与 % 不能混用：

| 比较 | visit | conversion | spend（USD/客户） |
|---|---:|---:|---:|
| Mens − No | +7.66 pp（+72.14%） | +0.681 pp（+118.84%） | +0.7698（+117.93%） |
| Womens − No | +4.52 pp（+42.61%） | +0.311 pp（+54.33%） | +0.4244（+65.02%） |
| Mens − Womens | +3.14 pp（+17.16%） | +0.369 pp（+29.48%） | +0.3454（+24.28%） |

换算到每千客户：Mens − No 约 +76.59 名访问客户、+6.805 名转化客户、+$769.83 两周消费额。

**识别假设下的读法。** 在随机分配、一致性、无干扰等假设下，历史实验支持两封邮件相对不发邮件提高了平均
访问、转化与消费；男装邮件的总体平均效应高于女装邮件（Mens − Womens 三项均显著）。不能由此推出
"所有客户都会获益"，也不能把消费额差直接当成利润。

**样本设计。** 三臂等分配、分析以组均值差为估计量，因此不需要协变量调整也能获得无偏的 ITT 估计；
未做回归调整，也就没有引入模型设定风险。

## RQ3 —— 统计推断：检验选择、多重校正与 Bootstrap

**为什么用 Z 与 Welch。** `visit`、`conversion` 是二元变量，原假设下的方差由合并比例决定，因此用 pooled
two-proportion Z 检验；`spend` 是连续变量且组间方差明显不同（SD 11.59 / 17.75 / 15.12），用不假设等方差的
Welch t 检验。

**区间与检验并非严格对偶。** 效应区间使用**非合并**方差的标准误加正态近似（逐项 95%）；Z 检验用合并比例、
Welch 用 t 分布。因此"CI 是否含零"与"p < 0.05"在极少数边界上可能不一致，Notebook 里专门输出了
`DecisionAgreement` 列来对照。没有为了让两者一致而修改任何一方的定义。

**多重检验。** 九项检验组成一个既有家族：未校正 9/9 拒绝、Bonferroni 8/9、Holm 9/9。Bonferroni 未通过的
是 Mens − Womens 的 `spend`（p = 0.0305 → 0.2742）。Holm 是本项目的主要校正口径；它控制这九项家族内的
族错误率，但**逐项 CI 仍不是同时（simultaneous）区间**，校正 p 值也不等同于校正区间。

**Bootstrap。** 只对 `spend` 做，按组内有放回抽样、保留各组原样本量、5,000 次、`random_state = 42`；
SE 取重采样效应的样本 SD（不除以 √B），区间用 2.5%/97.5% 百分位。三次比较复用同一批组均值，因此
Mens − No − (Womens − No) = Mens − Womens 精确成立（Notebook 内有断言）。结果与解析结果高度一致：

| 比较 | Bootstrap SE | 解析 SE | 比值 | 百分位 95% CI |
|---|---:|---:|---:|---|
| Mens − No | 0.144416 | 0.145247 | 0.9943 | [0.49566, 1.05777] |
| Womens − No | 0.130774 | 0.130333 | 1.0034 | [0.17117, 0.68820] |
| Mens − Womens | 0.158756 | 0.159617 | 0.9946 | [0.03322, 0.65797] |

Bootstrap 是重采样不确定性验证，不是独立数据，也不是"增大 B 就能提升实验功效"；bias 量级 0.001–0.003
属于 B = 5,000 的模拟误差。

## RQ4 —— 前瞻性设计：功效、样本量与 MDE

**设定。** 未来两组等分配、双侧两比例 Z 检验；基准率取历史对照组的实际转化率 p₀ = 122/21,306 =
0.0057261；目标绝对提升 0.2 pp；α = 0.05；目标功效 0.80。用 `statsmodels` 的 `power_proportions_2indep`
与 `brentq` 求根，样本量向上取整。

| 指标 | 结果 |
|---|---:|
| 每组所需 n | 26,218 |
| 两组总 n | 52,436 |
| 历史每组 21,306 时的功效 | 71.42% |
| 每组 21,306 时的 MDE | 0.00223796（0.2238 pp），为基准率的 39.08% |
| n = 26,217 / 26,218 的功效 | 0.7999950 / 0.8000099（验证向上取整的最小整数） |
| α = 0.05/9 时每组 n | 43,641（两组 87,282） |
| Spend 提升 $0.25 / $0.50 / $1.00 时每组 n | 56,449 / 14,113 / 3,529 |

**口径边界。** 这些都是给定假设下的正态近似规划结果，不代表历史实验的真实功效，也不是未来保证。
MDE 不是"硬检测门槛"，而是"在给定样本量与功效下可被检测的效应大小"。Bonferroni 行只是**单项**检验的
保守规划阈值，不能声称整个九项家族的联合功效达到 80%。Spend 规划为大样本正态近似，不是 Welch 精确功效；
同时假设两封邮件成本相同、业务只关心 ±提升。

**历史对照。** 历史实验对观测到的 Mens − No 转化提升（0.68 pp）功效充足，但对 0.2 pp 只有约 71% 功效——
这说明"结果显著"不等于"设计对更小的效应也有把握"，两者需要分开陈述。

## RQ5 —— 异质性与交互效应

**分组变量选择。** 只用处理前变量：`newbie`（0 = 老客户，1 = 新客户）与 `channel`（Multichannel / Phone / Web）。
`visit`、`conversion`、`spend` 是处理后变量：以 `visit` 分群会把中介或对撞变量放进条件集，破坏组间可比性，
因此代码层面直接拒绝（`estimate_subgroup_effects` 只接受 `COVARIATE_COLUMNS`）。

**CATE 与检验。** 子群体效应表分别 18 行（`newbie`）与 27 行（`channel`），每行都是"子群体 × 3 组比较 × 3 结果"。
交互检验只针对 Mens − No：`newbie` 3 项 + `channel` 9 项 = 12 项，作为一个**探索性**家族统一做 Holm。
子群体间检验比较的是 CATE 之差，用不重叠组的近似独立标准误 `sqrt(SE_A² + SE_B²)`，而不是分别看两组
是否显著（"一个显著一个不显著"不是交互效应检验）。

| 结果 | 老客户 CATE | 新客户 CATE | 新 − 老 | SE | p |
|---|---:|---:|---:|---:|---:|
| visit | 0.077833 | 0.075305 | −0.002528 | 0.006754 | 0.7082 |
| conversion | 0.006207 | 0.007396 | +0.001189 | 0.001843 | 0.5187 |
| spend | 0.577967 | 0.960020 | +0.382053 | 0.290661 | 0.1887 |

Spend 交互差的 95% CI 为 [−0.187631, 0.951737]。渠道维度的 Mens − No Spend CATE：Multichannel 1.209129、
Phone 0.564074、Web 0.850449。

**结论边界。** 12 项交互检验未校正显著 0 项、Holm 后 0 项（最小原始 p ≈ 0.1537，Holm 调整后全部为 1）。
这只能说明"在这两个分组变量下没有足够异质性证据"，不能证明效应同质，更不能把点估计最大的客群
（新客户 spend CATE 0.960）当成经证实的最优目标。此外，当前样本量对交互检验的功效有限，不显著也可能是
功效不足而非效应不存在。

**关于回归交互项的教学说明（本次未实现）。** 对模型 `Y = β0 + β1·T + β2·X + β3·(T·X) + ε`，在二元处理 T 与
二元处理前分组 X 的饱和线性均值模型下：老客户（X = 0）的 CATE = β1，新客户（X = 1）的 CATE = β1 + β3，
交互差 = β3。这也是为什么"两个子群体各自是否显著"不能替代 β3 的检验。本项目采用的是子群体均值差 +
差值标准误的等价做法，**没有**新增或拟合回归模型；即便拟合，β3 的因果解释仍依赖同样的识别假设。

## RQ6 —— 业务决策：利润率、成本、盈亏平衡与策略

**经济假设（非数据估计）。** 贡献利润率 m = 30%；不发邮件成本 $0.00；两封邮件成本均 $0.10/客户；
高成本情景 $0.20。人均增量净利润 = m × Spend ATE − 增量成本；ProfitSE = m × SE，利润 CI 由效应 CI 线性变换；
ROI = 净利润 /（**正的**）增量成本，增量成本为 0 时为 NaN。

| 比较 | 增量成本 | 净利润 | 利润 SE | 95% CI | 盈亏平衡成本 | ROI |
|---|---:|---:|---:|---|---:|---:|
| Mens − No | 0.10 | 0.130948 | 0.043574 | [0.045545, 0.216352] | 0.230948 | 1.3095 |
| Womens − No | 0.10 | 0.027324 | 0.039100 | [−0.049311, 0.103958] | 0.127324 | 0.2732 |
| Mens − Womens | 0 | 0.103624 | 0.047885 | [0.009771, 0.197478] | 0.103624 | 不适用 |

**读法。** Mens − No 的估计利润为正且逐项区间全在零以上 → 在假设下"发男装邮件"优于不发；
Womens − No 的区间跨零 → 证据不足。盈亏平衡成本 0.2309 表示：只要单封邮件成本低于 $0.2309，男装邮件的
点估计利润仍为正；若要求**利润 CI 下界 > 0**，成本需低于 $0.145545（= m × Spend 区间下界，即
0.3 × 0.485149；女装邮件对应 $0.050690）。Mens − Womens 的增量成本为 0，是因为两封邮件成本相同，**不是**营销成本为 0。

**敏感性与决策边界。** `figures/profit_sensitivity.png` 给出两封邮件相对不发邮件的利润随成本变化（假设 m = 30%，
阴影为逐项 95% CI）；`figures/profit_sensitivity_heatmap.png` 给出 5×5 的利润率 × 成本情景矩阵，色标围绕 0。
成本高于约 $0.23 时男装邮件点估计利润转负，女装邮件在约 $0.13 就已转负。

**候选策略。** 规则为：在每个子群体内比较相对不发邮件的候选；ExpectedProfit 最大化点估计利润，
Conservative 最大化逐项利润 CI 下界；最佳评分 ≤ 0 时选不发邮件。

| 情景 | 老客户 | 新客户 |
|---|---|---|
| $0.10、ExpectedProfit | Mens | Mens |
| $0.10、Conservative | 不发 | Mens |
| $0.20、ExpectedProfit | 不发 | Mens |

子群体利润：老客户 Mens +0.073390、Womens −0.065813；新客户 Mens +0.188006、Womens +0.119686。
按占比加权（老 0.49775、新 0.50225）得到 ExpectedProfit 策略的样本内 plug-in 价值 **0.13095589778461994**。

**重要边界。** 该价值与总体 Mens − No 净利润 0.130948 的差异（约 8e-6）来自有限样本权重与估计方式，
**事实上是同一个行动策略**：基准情景下"分群"= "统一发送男装邮件"。不能宣称分群提升利润，也不能把
0.130956 当成已验证的部署收益——它是 in-sample plug-in estimate。Conservative 规则是启发式规则，
不提供联合置信保证；不同成本情景下候选策略发生变化，也不构成对某策略优越性的证明。

## Limitations

1. **内部效度**：随机分配成立是 ITT 解释的前提；一致性（SUTVA）、无干扰（同一家庭/公司内互相影响）、
   无差异流失都未被直接检验。
2. **外部效度**：单一零售商、2008 年目录邮购时代、14 天窗口。今日的渠道结构、投递能力、促销强度不同。
3. **短期、低频结果**：转化率仅 0.57%（对照组），14 天窗口看不到复购、退订、品牌损害等长期效应。
4. **`spend` 分布**：零膨胀 + 长右尾，均值差与正态近似区间是可报告的，但尾部极端值对均值影响较大；
   因此同时给出 Welch 与 Bootstrap 结果。
5. **无客户 ID**：6,562 行完全相同却无法去重，保留全部样本；若原数据确实含重复客户，标准误会略被低估，
   但没有任何证据支持这一点。
6. **经济参数是假设**：30% 利润率、$0.10 成本直接决定利润排序与策略选择；报告用敏感性与热力图给出边界，
   而不是把某一组参数当作事实。
7. **选择导致的乐观偏差**：子群体策略在同一批数据上被挑选又被评价；Holm 控制指定家族的 FWER，
   不能消除"挑最大估计效应再报告其价值"的偏差。
8. **功效**：交互检验与分群策略的样本量未按交互效应设计，不显著不能证明同质。

## Next experiment

1. 基于业务真实成本与利润率，**预先固定**三臂比较：不发邮件 / 统一发送男装邮件 / 预先设定的分群策略。
2. 按业务关心的**利润差**（不是转化率差）做功效设计，并以真实邮件成本、履约成本与利润率区间做敏感性。
3. 使用真正独立的时间窗或客户群，避免在同一份数据上继续搜索"最优客群"再宣布验证成功。
4. 预注册主要终点、比较家族与校正方法；把 `visit`、`conversion`、`spend` 的角色（主要/次要/机制）写清楚。
5. 若关心渠道或新老客户差异，直接按交互效应做功效设计，而不是事后看子群体显著性。

## Reproducibility & references

- 环境：Python 3.14.6（Windows 11），NumPy 2.5.5、pandas 3.1.2、SciPy 1.18.1、statsmodels 0.15.0、
  matplotlib 3.11.2、seaborn 0.13.2、pytest 9.2.0；精确版本见 `requirements-lock.txt`。
- 复现命令：见 `README.md`（`pip install -e ".[dev]"` → `pytest tests/` → `nbconvert --execute` 五个 Notebook）。
- 证据：`docs/delivery_acceptance_report.md`（A01–A12 状态、实际命令、耗时、数值核对表）。
- 数据来源：[The MineThatData E-Mail Analytics And Data Mining Challenge](https://blog.minethatdata.com/2008/03/minethatdata-e-mail-analytics-and-data.html)
  （2008-03-20），文件 SHA-256 `0E5893329D8B93CEFECC571777672028290AB69865718020C78C7284F291AECE`，
  与本地 `data/hillstrom.csv` 一致。
- 许可：原始发布页没有明确数据许可声明，原始 CSV 不分发；代码许可未在本次交付中确定，故未添加 LICENSE。
- 方法库：`statsmodels.stats.proportion.power_proportions_2indep`、`proportions_ztest`、
  `statsmodels.stats.multitest.multipletests`、`scipy.stats.ttest_ind`、`scipy.optimize.brentq`、`scipy.stats.chisquare`。
