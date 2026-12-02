---
name: perf-test-report
description: >-
  将任意压测工具（Locust / k6 / JMeter / 通用 CSV）的原始产物，按通用 QA 压测标准 v1.0
  生成统一的单档离线 HTML 报告与 summary.json，执行五级判定、协助撰写合规结论并更新性能基线状态。
  当压测跑完需要出报告、汇总关键指标、接入 CI 性能门禁或登记性能基线时使用。
---

# 标准压测报告产制与基线登记（QA 标准 v1.0）

**核心铁律**：报告中的所有性能数字一律由内置脚本 [scripts/loadreport.py](./scripts/loadreport.py) 从原始产物自动计算，**严禁手算或篡改指标**；人只负责填写 `meta.yaml` 中的条件、门槛、服务端观测与结论，并对结论负责。

## 1. 标准执行步骤

1. **确认原始产物**
   - 支持 `--format`：
     - `locust-html`：Locust HTML 报告（`locust ... --html run.html`）
     - `locust-csv`：Locust CSV 前缀，不含 `_stats.csv`（推荐加 `--csv-full-history` 以获取目标请求稳态吞吐）
     - `k6-csv`：k6 CSV（`k6 run --out csv=run.csv script.js`）
     - `jmeter-jtl`：JMeter CSV 格式 JTL（`jmeter -n -t plan.jmx -l run.jtl`）
     - `generic-csv`：通用逐笔 CSV，列为 `timestamp,name,elapsed_ms,success,error,users`
   - 若用户只提供截图或手抄总表，**明确告知需要原始产物**，不得用估算数字出正式报告。

2. **探测精确目标请求名**
   - 不确定 `test.target_request` 或 `required_requests` 的精确名称时，先运行：
     ```bash
     python3 <skill_dir>/scripts/loadreport.py \
       --format <格式> \
       --input <原始产物路径或前缀> \
       --list-requests
     ```
   - `target_request` 必须与工具输出的请求名**完全一致**，找不到将直接判定「实验无效」，绝不用 `Aggregated` 替代。

3. **准备 `meta.yaml`**
   - 复制 [resources/meta.template.yaml](./resources/meta.template.yaml) 到本次报告目录 `reports/<场景>/<类型>/<YYYYMMDD-HHmm>/meta.yaml`。
   - 缺失的事实留空或写「未记录」，**不要猜测**；验收门槛无业务来源时不要填（报告会自动判定「仅观察」）。
   - 依赖检查：脚本仅需 Python 3.10+ 标准库；`meta` 用 YAML 格式需安装 `PyYAML`（无 PyYAML 时可改用同结构 `meta.json`）。

4. **首次运行生成报告与诊断终端输出**
   ```bash
   python3 <skill_dir>/scripts/loadreport.py \
     --format <格式> \
     --input <原始产物路径或前缀> \
     --meta reports/<场景>/<类型>/<YYYYMMDD-HHmm>/meta.yaml \
     --out reports/<场景>/<类型>/<YYYYMMDD-HHmm>
   ```
   - 输出：`report.html`（单档离线、无外部 CDN、支持明暗模式与打印）与 `summary.json`。
   - 退出码：`0` = `PASS` / `CONDITIONAL` / `OBSERVE`；`2` = `FAIL` / `INVALID`（可直接作为 CI 门禁）。

5. **按固定顺序判读并补齐服务端/压测机观测**
   - 判读顺序：`测试条件 → 实验有效性检核 → 门槛评估 → 时序趋势 → 请求明细 → 错误分析 → 服务端与压测机观测`。
   - 若出现异常、503、契约报错或需要深入归因，立即配合使用 `perf-test-triage`。
   - 将同时间窗的服务端观测（CPU / 内存 / 重启 / 错误日志 / 下游）与压测机状态补写入 `meta.yaml`。

6. **撰写结论并重新生成最终报告**
   - 填写 `meta.yaml` 的 `conclusion`：`summary`（一句话带关键数字）、`scope`（适用条件）、`findings`（带数字与时间点）、`limitations`、`next_steps`、`baseline_status`。
   - 重新执行一次 `loadreport.py`，确保最终 `report.html` 与 `summary.json` 包含完整结论与观测。

7. **更新基线登记（如适用）**
   - 按 [references/baseline-lifecycle.md](./references/baseline-lifecycle.md) 的 4 状态机规则，同步专案基线记录（模板见 [resources/baseline-registry.template.json](./resources/baseline-registry.template.json)）。

8. **交付结果**
   - 交付 `report.html` 与 `summary.json` 路径；在对话中简洁回报**总判定 + 一句话核心结论 + 待补证/下一步**，不堆砌冗长原始数据表。

## 2. 必看指标、判定规则与结论铁律

完整三级指标口径与五级判定矩阵详阅 [references/metrics-and-verdict-spec.md](./references/metrics-and-verdict-spec.md)。撰写结论前必须逐条自检以下红线：

- **实验无效不下性能结论**：只写明无效原因与实验修正项。
- **无服务端证据不断言根因**：只客观描述客户端现象，不说“DB 瓶颈 / 连接池耗尽”。
- **不把「曾达到 N 人」写成「可稳定支撑 N 人」**：必须看升压耗时、有效采样时长与失败分布。
- **不把「最高档正常」写成「容量上限为 N」**：应记为「当前测试边界尚未找到」。
- **不把「单用户通过」解读为「容量只有 1」**：单用户验活仅证明链路可用。
- **不把服务端耗时字段冒充端到端耗时**：例如 `timeCost` 须注明为服务端局部口径；若分位数异常接近 0，先排查字段缺失。
- **不遗漏同名错误行**：同一请求名的成功行与 HTTP/业务错误行必须合并计失败率。
- **严禁为变绿篡改测试**：不删契约字段、不放宽业务断言、不用 `Aggregated` 替代表现。
