# 目标验收表

> 对照报名立项时的「项目目标简述」逐条验收。每条给出可复核的证据（文件/命令/原始返回）。
> 状态：⬜ 未开始 / 🟡 进行中 / ✅ 通过　（更新于 2026-12-30）

## 一、场景与痛点对应的验收项

| # | 验收项 | 验收方法 | 证据 | 状态 |
|---|---|---|---|---|
| A1 | 能用一条命令解析旧 `.eprj3`，输出器件/网络清单 | 运行命令，检查输出 | 尚未封装为一键命令（目前用无头 JS 抓取器件/网表） | ⬜ |
| A2 | 能根据改版需求输出差异清单（ECO） | 对照输入需求人工核对差异项 | 本次 ECO 由人工/Agent 列出，见 Case 1 BOM 清单；自动生成待补 | ⬜ |

## 二、核心功能验收项

| # | 验收项 | 验收方法 | 证据 | 状态 |
|---|---|---|---|---|
| B1 | 原理图支持删除器件、新增器件（从立创库搜索选型） | Case 1 运行前后网表对比 | `cases/case1_gnss_v69_to_v615/evidence/bom_changes.md`、`netlist_compare.json` | ✅ |
| B2 | 原理图支持改网络（导线 net 属性）且无旧网络残留 | Case 1 网表逐脚比对 | `netlist_compare.json`（83 网，0 处意外差异） | ✅ |
| B3 | PCB 支持器件删/增/挪位/旋转/换层 | Case 1 坐标与层核对；Case 2 横卧重排 + T12（U1 转 180°、TP/LED/U12/U13 挪位、板框 84.1→72.0） | Case 1 README；`cases/case2_gnss_v69_relayout/README.md` + `evidence/edits/`；成品工程 `project/` | ✅ |
| B4 | PCB 走线/过孔/铺铜同步更新，重灌铺铜完成 | Case 1 DRC 与铺铜统计；Case 2 Freerouting+A* 重布后 DRC 与铺铜统计 | `case1 .../drc_summary.json`（951 线 / 154 孔 / DRC 0）；`case2 .../evidence/drc_final.json`（1684 线 / 261 孔 / 4 铺铜 / DRC 0，R3c 终态） | ✅ |
| B5 | 输出改版记录（改了什么、依据、验证结果） | 查看生成的报告文件 | `cases/case1_gnss_v69_to_v615/README.md`、`cases/case2_gnss_v69_relayout/README.md` + 各自 `evidence/` | ✅ |

## 三、EDA 接入验收项

| # | 验收项 | 验收方法 | 证据 | 状态 |
|---|---|---|---|---|
| C1 | 实质调用 `lceda-pro` CLI 读写 `.eprj3`（非预设假结果） | 运行日志 / 会话记录 | `tools/run_work.py` + 各阶段 result JSON（如 `final_verify_raw.json`、`sync_bt_result_raw.json`）；版本 4.1.128 | ✅ |
| C2 | 使用 `sch_Primitive*` / `pcb_Primitive*` / `rebuildAllCopperRegions` / `pcb_Drc` 等 API | 代码与运行日志 | `cases/case1_gnss_v69_to_v615/scripts/*.js`、`cases/case2_gnss_v69_relayout/scripts/*.js`（含 `t12_apply.js`、`t12_diag.js`、`work_final_verify.js`、`t12_export_gerber_final.js` 等） | ✅ |

## 四、交付与验证验收项

| # | 验收项 | 验收方法 | 证据 | 状态 |
|---|---|---|---|---|
| D1 | 交付 Agent Skill / Workflow 可运行形态 | 按 README 安装运行 | 根目录 `SKILL.md`（通用 Agent Skill：前置条件/Step 0~6 工作流/验证门禁/异常处理/边界）；`tools/run_work.py`、`tools/verify_revision.py` + Case 1/2/3 可跑；离线自测 `cases/case3_verify_cli/run_case.py` ALL PASS | ✅ |
| D2 | 至少 3 个可运行测试案例 | 逐个跑通 | **3/3**：Case 1（回填+换件）、Case 2（横卧重排+T12/R2/R3 布局优化）、Case 3（`tools/verify_revision.py` 网表比对+DRC 报告，`run_case.py` 7 项全过含 2 个负对照；GitHub Actions 离线 CI 自动跑） | ✅ |
| D3 | 真实 6 层 GNSS 板改版案例通过：网表逐脚一致、DRC 无电气违规 | Case 运行记录 | Case 1 `drc_summary.json` total 0 / `netlist_compare.json` 0 意外差异；Case 2 `evidence/drc_final.json` total 0、`evidence/netlist_compare.json` 80 网 392 脚 0 差异；Case 3 独立复核同上 | ✅ |
| D4 | 演示视频（场景/操作/结果/异常处理/完成情况） | 视频链接 | 尚未录制；脚本/发布文案见 `docs/submission.md` | ⬜ |
| D5 | 模型兼容性验证记录（至少 1 家，模型名+版本+样例+预期+命令） | 文档 | `docs/model-compatibility.md`（DeepSeek-V4.1-Flash，1 家） | ✅ |
| D6 | README 与视频均保留话题 `#嘉立创EDA AI生态热身赛` | 人工检查 | README 已含；视频发布信息待补 | 🟡 |

> 说明：D1/D2 未完成的部分（通用 CLI/Skill、Case 3）与 D4 视频会在后续提交前继续补齐；已完成的 Case 1 / Case 2 证据为真实运行产物，未打样/未上电实测。
