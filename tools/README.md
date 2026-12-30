# tools

当前已放入真实案例用到的运行脚本与验证 CLI；通用 Agent Skill 封装仍在进行中。

## 目录

- [`verify_revision.py`](verify_revision.py)：**零依赖验证 CLI（Case 3）**
  - `netlist-diff SCH.protel PCB.protel [--json OUT] [--md OUT]`：Protel2 网表逐网逐脚比对；一致 exit 0，有差异 exit 1
  - `drc-report DRC.json [--json OUT] [--md OUT]`：归一化 `drc_final.json` / `drc_summary.json` / `final_verify_raw.json` 并输出可读报告；total 0 → exit 0
  - 自测：`python cases/case3_verify_cli/run_case.py`（6 项全过）
- [`run_work.py`](run_work.py)：无头运行入口 —— `lceda-pro open --headless true` 获取 `sessionId`，`invoke --code-file` 执行 JS，最后关闭会话。使用前把文件顶部 `EXE` 改为本机 `lceda-pro.exe` 路径。
- [`../cases/case1_gnss_v69_to_v615/scripts/`](../cases/case1_gnss_v69_to_v615/scripts/)：Case 1 实际用到的 JS 脚本与数据：
  - `work_fp_write2.js` + `fp_targets3.json`：封装源焊盘几何对齐（含圆角）
  - `work_fix_round2.js` / `work_fix_round3.js` + `u1_pads_target.json`：过孔网络修正、J5/U1 封装焊盘改写
  - `work_fix_nc.js`：GND 缝合孔与短线
  - `work_add_bt.js` / `work_sync_bt.js`：BT1/BT2 电池焊盘
  - `work_final_verify.js`：重开工程复验数量与 DRC
  - `v615_port_data.json`：V6.15 走线/过孔/铺铜移植数据

## 运行示例

```bash
python tools/run_work.py \
  cases/case1_gnss_v69_to_v615/project \
  cases/case1_gnss_v69_to_v615/scripts/work_final_verify.js \
  verify_result.json
```

> 预期输出中 `drc.total` 应为 `0`，`comps=128 / pads=529 / lines=951 / vias=154 / pours=4`。
> 注意：直接运行 Case 1 的其他修改脚本前请先备份 `project/` 目录；这些脚本依赖会话现场与固定路径。
