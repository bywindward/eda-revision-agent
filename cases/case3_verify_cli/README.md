# Case 3 · 一键网表比对 + DRC 报告 CLI（`tools/verify_revision.py`）

> 目标：把 Case 1 / Case 2 中“导出 Protel2 网表→逐脚比对→汇总 DRC→写报告”的人工步骤做成零依赖、可离线运行的确定性 CLI。
> 结果：**✅ 已实测（2026-12-30）**，基于 Case 2 真实 Protel2 网表（80 网 / 392 脚）与 Case 1/2 真实 DRC 证据 JSON，全部通过。

## 1. 交付物

- 工具：[`tools/verify_revision.py`](../../tools/verify_revision.py)（纯 Python 3.9+ 标准库，无第三方依赖）
- 自测：[`run_case.py`](run_case.py)（自动跑 7 项检查，含 2 个注入缺陷负对照）
- 输入：[`inputs/`](inputs/)
  - `case2_sch.protel.txt` / `case2_pcb.protel.txt`：Case 2 真实工程的原理图 / PCB Protel2 网表（由 `t12_netlist_dump.js` 在嘉立创EDA专业版 4.1.128 无头会话导出）
  - `case2_pcb_mutated_missing_J5-2.protel.txt`：**注入缺陷版**（从 SD_CS 网络删掉 J5-2 一行），用于验证 CLI 真能报错而不是永远 PASS
- 期望输出：[`expected/`](expected/)（`netlist_diff_case2.json/.md`、`drc_case1.*`、`drc_case2.*`）

## 2. 用法

```bash
# 1) 原理图 vs PCB 网表逐脚比对（退出码 0=一致，1=有差异，2=用法/解析错误）
python tools/verify_revision.py netlist-diff \
  cases/case3_verify_cli/inputs/case2_sch.protel.txt \
  cases/case3_verify_cli/inputs/case2_pcb.protel.txt \
  --json diff.json --md diff.md

# 2) DRC 结果归一化报告（兼容 drc_final.json / drc_summary.json / final_verify_raw.json{ok,value}）
python tools/verify_revision.py drc-report \
  cases/case2_gnss_v69_relayout/evidence/drc_final.json \
  --json drc.json --md drc.md

# 3) 一键自测（全部 7 项，含 2 个负对照）
python cases/case3_verify_cli/run_case.py
```

## 3. 验收 / 实测结果（2026-12-30）

| # | 测试 | 预期 | 实际 | 状态 |
|---|---|---|---|---|
| T1 | Case 2 真实 sch vs pcb 网表 | 一致：80 网 / 125 件 / 392 脚 / 0 差，exit 0 | nets 80=80，pins 392=392，`net_pin_diffs=[]`，exit 0 | ✅ |
| T2 | 注入缺陷：删掉 SD_CS 的 J5-2 | 检出差异，exit 1 | `net_pin_diffs=[{net:"SD_CS", only_sch:["J5-2"], only_pcb:[]}]`，pins 392 vs 391，exit 1 | ✅ |
| T3.1 | `drc-report` Case 1 `drc_summary.json` | total 0，128/529/951/154/4 | 一致，exit 0 | ✅ |
| T3.2 | `drc-report` Case 1 `final_verify_raw.json` | total 0，128/529/951/154/4 | 一致，exit 0 | ✅ |
| T3.3 | `drc-report` Case 2 `drc_final.json` | total 0，125/524/1587/245/4 | 一致，exit 0 | ✅ |
| T3.4 | `drc-report` Case 2 `final_verify_raw.json` | total 0，125/524/1587/245/4 | 一致，exit 0 | ✅ |
| T4 | 负对照：`drc_mutated_one_violation.json`（注入 1 条间距违规） | `drc-report` 报 FAIL，total 1，exit 1 | `passed=false, total=1, by={"Safe Spacing / copperThickness1oz":1}`，exit 1 | ✅ |

自测输出：
```
[PASS] T1 real Case2 sch vs pcb -> PASS (80 nets / 392 pins / 0 diff), exit=0
[PASS] T2 injected defect (J5-2 removed from SD_CS) -> FAIL expected, detected: [{'net': 'SD_CS', 'only_sch': ['J5-2'], 'only_pcb': []}], exit=1
[PASS] T3.1 drc-report cases\case1_gnss_v69_to_v615\evidence\drc_summary.json -> PASS (comps=128 pads=529 lines=951 vias=154 total=0), exit=0
[PASS] T3.2 drc-report cases\case1_gnss_v69_to_v615\evidence\final_verify_raw.json -> PASS (comps=128 pads=529 lines=951 vias=154 total=0), exit=0
[PASS] T3.3 drc-report cases\case2_gnss_v69_relayout\evidence\drc_final.json -> PASS (comps=125 pads=524 lines=1587 vias=245 total=0), exit=0
[PASS] T3.4 drc-report cases\case2_gnss_v69_relayout\evidence\final_verify_raw.json -> PASS (comps=125 pads=524 lines=1587 vias=245 total=0), exit=0
[PASS] T4 negative control: injected 1 DRC violation -> FAIL expected (total=1, by={'Safe Spacing / copperThickness1oz': 1}), exit=1
RESULT: ALL PASS
```

## 4. 已知边界（如实说明）

- `netlist-diff` 比对的是 **Protel2 文本网表**（原理图/PCB 各自在 EDA 中导出）；导出本身仍依赖嘉立创EDA专业版 CLI（`t12_netlist_dump.js`）。
- `drc-report` 只做**结果归一化与报告**，不替代 EDA 的 `pcb_Drc.checkDetailed()` 实机 DRC。
- 不能识别“网络名不同但拓扑等价”的重命名（Protel2 网表按网名比对；如改名需在网表层先统一）。
- 不做连接器机械脚/有意差异白名单（Case 1 的 3 项有意差异见 Case 1 README）；需要白名单时先对输入做归一化。
