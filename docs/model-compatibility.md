# 模型兼容性与多 Agent 协同记录

> 原则：只记录**真实发生**的事；同任务横向基准与真实多 Agent 协同开发分开写，不互相冒充、不虚报。

## 一、同任务模型兼容性实测（严格口径）

| 厂商 | 模型名称 / 版本 | 宿主 / 接入 | 测试日期 | 测试样例 | 预期结果 | 实际结果 | 证据 |
|---|---|---|---|---|---|---|---|
| DeepSeek | DeepSeek-V4.1-Flash | WorkBuddy Agent + 嘉立创EDA专业版 4.1.128（`lceda-pro` CLI，headless） | 2026-12-25 | Case 1：原生 GNSS V69 工程回填 V6.15（13P）并 DRC 清零 | 网表 83 网逐脚一致（仅已知有意差异）；DRC total = 0；工程可重开复验 | 达成：DRC total 0（间距 0 / 未连接 0 / 网表错误 0）；128 件 / 529 焊盘 / 951 线 / 154 孔 / 4 铺铜；83 网 0 处意外差异 | [`cases/case1_gnss_v69_to_v615/`](../cases/case1_gnss_v69_to_v615/README.md)、`evidence/drc_summary.json`、`evidence/netlist_compare.json` |

### 本任务的验证命令（不依赖特定模型）

```bash
python tools/run_work.py \
  cases/case1_gnss_v69_to_v615/project \
  cases/case1_gnss_v69_to_v615/scripts/work_final_verify.js \
  verify_result.json
```

判定标准：输出 JSON 中 `drc.total == 0`，且 `comps=128, pads=529, lines=951, vias=154, pours=4`。
Case 2 / Case 3 另有独立离线校验：`python cases/case3_verify_cli/run_case.py`（网表 82 网 390 脚 0 差、DRC total 0 报告）。

## 二、真实多 Agent / 多平台协同开发记录（同一模型、3 个宿主；不是横向基准）

> 本项目实际由 **3 个不同宿主/平台的 AI Agent** 在同一个协作台里接力完成（写锁防并发冲突、`03_工作日志.md` 只追加、`08_全量知识交接手册` §11.2 追加式沉淀隐性知识）。
> **三个 Agent 底层模型均为 DeepSeek-V4.1-Flash**（用户 2026-12-30 确认）；因此这是“同一模型跨宿主协作”记录，**不是**多家模型厂商横向实测。
> 它证明的是：交付形态（CLI + JS 脚本 + 证据链 + 协作协议 + `SKILL.md`）可以让不同 Agent 宿主真正接力完成同一块 6 层板的改版并复验。

| 署名 | 宿主 / 平台 | 模型 | 负责的真实工作 | 可复核证据 |
|---|---|---|---|---|
| **AI-A** | WorkBuddy Agent | DeepSeek-V4.1-Flash | 建立协作规则与写锁；全量知识交接手册；Case 1 原生 V69→V6.15(13P) 回填与 DRC 0；精确渲染 `render_exact.py`；Case 3 验证 CLI；`SKILL.md` 通用 Agent Skill；本仓库文档/发布 | Case 1 产物；`tools/verify_revision.py`；`cases/case3_verify_cli/`；`SKILL.md`；`AI协作台/03_工作日志.md`、`08_全量知识交接手册_给任意AI.md` |
| **AI-B** | DeepSeek Harness | DeepSeek-V4.1-Flash | KiCad 母版 V6.20/V6.21 电气体检与修复（GND 缝合孔、丝印/courtyard、VSYS/BAT+ 加粗、C23 挪位）；把 KiCad V6.21 导入立创EDA原生工程（为 V69 券合规路线铺路） | `AI协作台/03_工作日志.md` 2026-12-19 各条；`GNSS_Board/_lab/eda/` 导入脚本与 `import_kicad_zip*.js`；V6.21 母版 |
| **AIC** | 千问办公 | DeepSeek-V4.1-Flash | T12 横卧布局改造（U1 转 180° 天线朝外、TP 移出按键下方同面空旷处、LED 靠右缘、U12/U13 移安静区、OUTLINE 84.1→72、125/125 位号角度对齐）；Freerouting+A* 重布清零 DRC；审计后 R2/R3 优化；Case 2 成品/证据、变更记录与多次提交 | Case 2 产物；`docs/target-acceptance.md`；`AI协作台/03_工作日志.md` 2026-12-27 各条；`08_全量知识交接手册` §11.2 多条精华笔记 |

### 多 Agent 协作的关键机制
1. **单一事实源 + 只追加日志**：`01_当前状态.md`、`02_任务看板.md`、`03_工作日志.md`、`08_全量知识交接手册`；谁接班先读，干完写回。
2. **写锁 + 强制笔记**（`lock.py`）：`claim` 时在手册 §11.2 自动写「⏳ 待补精华」占位，`release` 时占位未替换就拒绝放锁，避免长上下文/压缩后忘记沉淀隐性知识。
3. **证据链优先于口头结论**：每轮改板必须重开 DRC 0、Protel2 网表逐脚 0 差、存快照 + 备份；`render_exact.py` 直接从 `.epcb2` 落盘态只读渲染。

## 三、项目历程中实际使用过的模型版本（同一厂商 DeepSeek，用户确认）

> 2026-12-30 用户确认：本项目从开始到现在先后用过的模型如下（**同属 DeepSeek 一家厂商**，不是多家厂商）：

| 阶段（按使用先后） | 模型 | 备注 |
|---|---|---|
| 1 | DeepSeek V4 Pro | 项目早期使用 |
| 2 | DeepSeek V4.1 Flash | Case 1 / 早期改版阶段记录为 DeepSeek-V4.1-Flash |
| 3 | DeepSeek V4.1 Flash 1017 | 中期版本（具体 snapshot 名称以平台为准） |
| 4 | DeepSeek Flash 1214 | 晚期/近期版本（具体 snapshot 名称以平台为准） |

口径说明：
- 按**模型厂商**计仍是 **1 家（DeepSeek）**；按**模型版本/快照**计是 **4 个**（真实用过，不是横向评测）。
- 本项目没有做“同一任务 × 4 个版本”的受控横向基准，因此不把这 4 个版本写成“4 个模型通过率”；已归档的证据只覆盖 Case 1（WorkBuddy / DeepSeek-V4.1-Flash）与多宿主协同（均为 DeepSeek-V4.1-Flash）。
- 3 个宿主（WorkBuddy / DeepSeek Harness / 千问办公）底层模型均为 DeepSeek-V4.1-Flash（用户确认）；跨宿主协同记录见第二节。

## 四、未实测

OpenAI、Anthropic、Google、阿里通义千问、月之暗面等其它**厂商**模型尚未在同一任务上横向实测，因此不计入“已实测厂商数”；多 Agent 协同与同厂商多版本使用记录见上表（不折算为多厂商兼容性数量）。
后续如完成横向实测，按第一节表格格式（模型名+版本、样例、预期、命令、实测记录）追加。
