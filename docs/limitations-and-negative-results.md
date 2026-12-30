# 已知边界、负对照与负结果（如实记录）

> 原则：**DRC 0 不等于改对了，跑通一次不等于通用。** 本文件集中写清哪些验证过、哪些没验证、哪些做法是故意留的反例，防止把“样例跑通”夸大成“全自动可靠”。

## 1. 已验证 vs 未验证（证据分层）

| 层级 | 内容 | 证据 | 能说明什么 / 不能说明什么 |
|---|---|---|---|
| 离线确定性校验 | Case 3 `tools/verify_revision.py`（`netlist-diff` / `drc-report`） | `cases/case3_verify_cli/run_case.py`（7 项全过，含 2 个负对照）；GitHub Actions `.github/workflows/ci.yml` 自动跑 | 工具本身对 Protel2 网表/DRC JSON 的解析、比对、退出码正确；**不需要 EDA** |
| 真实 EDA 闭环（只读复验） | 无头打开 Case 1/2 成品工程跑 `pcb_Drc.checkDetailed()`、导网表 | `cases/case1.../evidence/`、`cases/case2.../evidence/`（重开 DRC total 0、网表 80 网 392 脚 0 差） | 工程在当时本机 LCEDA Pro 4.1.128 下重开复验通过 |
| 真实改版过程 | Case 1 换件回填；Case 2 横卧重排 + T12/R2/R3 优化 | 各案例 `README.md`、`scripts/`、`evidence/` | 这套工作流+脚本在**这一块 6 层板**上真实走通；不等于任意工程一键可用 |
| 多宿主协同 | 3 个宿主（WorkBuddy / DeepSeek Harness / 千问办公）接力（同一模型 DeepSeek-V4.1-Flash） | `docs/model-compatibility.md` 第二节 | 证明交付形态可跨宿主按文件协议交接；**不是**多厂商横向基准 |
| **未验证** | 打样/贴片/上电实测、SI/PI/热仿真、任意板型泛化、多厂商同任务基准、Gerber 与原生工程逐层一致性自动闸门 | — | 提交材料里不得写“已实测可用/已打样通过” |

## 2. 负对照（故意做错，必须能被抓住）

只做“正例 PASS”无法证明校验器不是“永远 PASS”；本项目保留了两个反例输入：

| 编号 | 负对照 | 注入的错 | 期望行为 | 实测结果 |
|---|---|---|---|---|
| N1 | `cases/case3_verify_cli/inputs/case2_pcb_mutated_missing_J5-2.protel.txt` | 从 PCB 网表 `SD_CS` 网络删掉 `J5-2` | `netlist-diff` exit 1，并定位到 `SD_CS` 差 `J5-2` | ✅ 命中：pins 392 vs 391，`net_pin_diffs=[{net:"SD_CS", only_sch:["J5-2"], only_pcb:[]}]` |
| N2 | `cases/case3_verify_cli/inputs/drc_mutated_one_violation.json` | 注入 1 条 `Safe Spacing / copperThickness1oz` 违规 | `drc-report` exit 1，`total=1` 并按类别列出 | ✅ 命中：`total=1`，`by={"Safe Spacing / copperThickness1oz": 1}` |

CI 每次 push 都会重跑 N1/N2；若校验器退化成“永远 PASS”，CI 会变红。

## 3. 真实踩过的坑 / 负结果（不要重犯）

1. **`pcb_PrimitivePad.modify/delete` 对器件焊盘不落盘**：改焊盘必须改项目库封装源（`lib_Footprint.openInEditor → getDocumentSource → 改 PAD → updateDocumentSource → closeDocument`）；否则表面改了、重开就还原。
2. **无头新会话直接 DRC/铺铜报“主题消息在画布内没有相关订阅”**：必须 `openDocument → waitForDocumentReady → activateDocument → sleep(1500ms+)`。
3. **导入/换环境后铺铜是空壳**：大量 `No Connection` 是假断，先 `rebuildAllCopperRegions()` 重灌再判断；仍要单独核对 GND 浮空岛。
4. **`netlistComparison` 会报假差异**（KiCad 导入工程曾报 81 条假 NET diff）：只信 Protel2 逐脚比对（`verify_revision.py netlist-diff`）。
5. **DRC 0 不是充分条件**：改过原理图/器件后，必须同时过网表逐脚门禁；DRC 只检查几何/间距，不保证网络连接意图正确。
6. **SMD 圆角/焊盘 0.02–0.05 mm 差会触发 0.1 mm 规则违规**：改封装源时按真实封装补圆角比例（EDA `radius` = 较小边/200）。
7. **Freerouting 漏线/跨区线**：大改版后常漏跨区网络（历史漏过 `USB_DM`）；必须重导网表逐脚核对 + 用离线 A* 补线，不能只信“跑完无报错”。
8. **新走线会割断靠铺铜连通的 GND**：出现 NC 不等于没布线，要补过孔落主平面并复查连通。
9. **EDA API 删不掉 OUTLINE 旧线、FR 直接回填的 SES 图元 ID 重排**：改板框/回填 SES 要按几何/文本处理并保留可回滚备份。
10. **OUTLINE 与铺铜区可以不一致**：曾出现实际 OUTLINE 84.1 mm、铺铜/布线区 72.0 mm（右侧 12.1 mm 空板）；尺寸验收要读 OUTLINE 层，不要只看铺铜/DSN。

## 4. 能力边界（如实声明）

- **不是一句话全自动画板**：需求拆解、器件选型、拓扑与布局取舍仍由人/Agent 判断；本项目强在“增量改版 + 机器可判定的验证与证据链”。
- **Case 1/2 过程脚本**部分固定了本机路径/依赖前序状态，是**可复核样例**，不是开箱即用通用 CLI；通用部分见 `SKILL.md`、`tools/verify_revision.py`、`tools/run_work.py`。
- **`verify_revision.py` 不做**：网络改名但拓扑等价的识别、有意差异白名单（Case 1 的 3 项有意差异需先人工归一）、不替代 EDA 实机 DRC。
- **同任务多模型横向基准未做**：目前只实测 DeepSeek-V4.1-Flash（WorkBuddy）；多宿主协同不等于多厂商实测。
- **制造一致性闸门未做**：尚未把 Gerber/BOM/CPL 与原生工程做逐层自动比对（Case 2 仅导出 Gerber 并目视/统计核对）；这是下一步可补的方向。
- **尚未打样、贴片、上电测试**：所有“DRC 0 / 网表 0 差”都只是 EDA 设计验证结果，不能替代实板验证。

## 5. 下一步建议（按价值排序）

1. Gerber/BOM/CPL ↔ 原生工程一致性校验闸门（参考生产包验真思路，接入 `verify_revision.py`）；
2. 把 `SKILL.md` 拆成“精简主入口 + 按需 references/”以减少常驻上下文；
3. 若有机会，在同一 Case 上补第二家模型做真实横向基准（没有就继续如实写未做）。
