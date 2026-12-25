# 模型兼容性实测记录

> 原则：只记录**真实跑过同一任务**的厂商/模型；未实测的不预填、不推测。

## 已验证（截至 2026-12-25）

| 厂商 | 模型名称 / 版本 | 宿主 / 接入 | 测试日期 | 测试样例 | 预期结果 | 实际结果 | 证据 |
|---|---|---|---|---|---|---|---|
| DeepSeek | DeepSeek-V4.1-Flash | WorkBuddy Agent + 嘉立创EDA专业版 4.1.128（`lceda-pro` CLI，headless） | 2026-12-25 | Case 1：原生 GNSS V69 工程回填 V6.15（13P）并 DRC 清零 | 网表 83 网逐脚一致（仅已知有意差异）；DRC total = 0；工程可重开复验 | 达成：DRC total 0（间距 0 / 未连接 0 / 网表错误 0）；128 件 / 529 焊盘 / 951 线 / 154 孔 / 4 铺铜；83 网 0 处意外差异 | [`cases/case1_gnss_v69_to_v615/`](../cases/case1_gnss_v69_to_v615/README.md)、`evidence/drc_summary.json`、`evidence/netlist_compare.json` |

### 本次任务的验证命令

```bash
python tools/run_work.py \
  cases/case1_gnss_v69_to_v615/project \
  cases/case1_gnss_v69_to_v615/scripts/work_final_verify.js \
  verify_result.json
```

判定标准：输出 JSON 中 `drc.total == 0`，且 `comps=128, pads=529, lines=951, vias=154, pours=4`。
该命令本身不依赖特定模型；模型兼容性指由该模型驱动的 Agent 能否完成同一改版任务并产出上述可复核结果。

## 未实测

OpenAI、Anthropic、Google 及其它厂商/模型**尚未在同一任务上实测**，因此不计入已验证厂商数。
后续如完成实测，按上表格式（模型名+版本、样例、预期、命令、实测记录）追加。
