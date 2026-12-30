---
name: eda-revision-agent
description: >-
  AI-driven incremental revision for EasyEDA Pro / JLCEDA Pro (嘉立创EDA专业版) .eprj3 projects:
  edit schematic and PCB via the built-in lceda-pro CLI (headless), reroute/re-pour, then verify
  with DRC + pin-by-pin Protel2 netlist diff and export Gerber. Trigger on: 嘉立创EDA 改版, EDA 增量改版,
  换器件, PCB 重新布局/旋转/换层/重排, DRC 清零, 网表逐脚核对, lceda-pro CLI, .eprj3/.epcb2.
  Use when an existing native EDA project must be changed in place with machine-checked evidence.
---

# EDA Revision Agent — 通用 Agent Skill

把一块**原生嘉立创EDA专业版（LCEDA Pro）`.eprj3` 工程**按需求做增量改版，并用**机器可判定的证据**收尾：重开 DRC total 0、Protel2 网表逐脚 0 差、可读报告、可回滚快照。

> 适用：换器件 / 换封装、布局重排 / 旋转 / 换层、改网络、走线/过孔/铺铜同步、验收与出 Gerber。
> 不适用：替代硬件设计判断（选型、拓扑设计）、不做实板测试。

## 1. 前置条件（缺一不可）

| 依赖 | 说明 |
|---|---|
| 嘉立创EDA专业版（LCEDA Pro） | 实测 **v4.1.128**（Windows）；CLI 是客户端自带 `lceda-pro.exe`；无头模式 `--headless true`。网页版没有 CLI。 |
| `lceda-pro` 可在命令行调用 | 不在 PATH 就用绝对路径；`tools/run_work.py` 顶部 `EXE` 改成你的 `lceda-pro.exe` 路径 |
| Python 3.9+ | `tools/verify_revision.py`、`tools/run_work.py` 只用标准库，**零第三方依赖** |
| 可选：Java 25 + Freerouting 2.6.0 | 大改版重布线时用：`java.exe -jar freerouting-2.6.0.jar -de in.dsn -do out.ses -mp 12 -mt 2 --router.optimizer.enabled=false`（必须 Java 25，别开 optimizer） |
| 可选：easyeda-cli 官方 Skill | 查 CLI/API/格式时用：`lceda-pro --help`、`lceda-pro doc api --class-name <Class> --method-name <method>` |

先自检环境：
```bash
lceda-pro --help                                    # 能看到 open/invoke/session/doc 等子命令
python tools/verify_revision.py --help              # 验证 CLI 可用
python cases/case3_verify_cli/run_case.py           # 离线自测：7 项全过（含 2 个负对照，不需要 EDA）
```

## 2. 仓库地图（先看真实案例再动手）

| 路径 | 内容 |
|---|---|
| `SKILL.md` | 本文件（工作流与门禁） |
| `tools/run_work.py` | 无头运行 JS：`open --headless true --path <工程.eprj3>` → `invoke --session <id> --code-file <js>` → `session close --destroy true` |
| `tools/verify_revision.py` | **独立验证 CLI**：`netlist-diff`（Protel2 逐网逐脚）、`drc-report`（归一化 DRC JSON → 报告） |
| `cases/case1_gnss_v69_to_v615/` | 真实案例 1：原生 V69 → V6.15(13P) 换件回填，DRC 0（含成品工程、证据、脚本） |
| `cases/case2_gnss_v69_relayout/` | 真实案例 2：同板横卧重排 + T12/R2/R3 布局优化，DRC 0（含成品工程、证据、脚本、渲染） |
| `cases/case3_verify_cli/` | 真实案例 3：验证 CLI 的输入/期望输出/自测（含注入缺陷网表） |
| `docs/` | 目标验收表、模型兼容与多 Agent 协同记录、提交稿/视频脚本 |

**先跑一遍不改工程的验证**，确认你能读/验再来改：
```bash
python cases/case3_verify_cli/run_case.py
python tools/run_work.py cases/case1_gnss_v69_to_v615/project \
  cases/case1_gnss_v69_to_v615/scripts/work_final_verify.js verify_result.json
# 预期 drc.total = 0，comps=128 pads=529 lines=951 vias=154 pours=4
```

## 3. 工作流（7 步，每步有门禁）

### Step 0 — 需求与红线确认
- 明确要改什么（器件/网络/位置/板框/丝印…）、**不要改什么**（已定型布局、机械约束、禁布区）。
- 确认用户在工程目录之外还有无协作者；多 Agent/多人协作时先拿写锁、写交接记录（参考本文 §6）。
- 在 `work/` 下工作，**先备份**：`cp -r <工程目录> <工程目录>_BAK_<时间>`。

### Step 1 — 读工程（只读）
用无头 JS 读出：器件数/坐标/层/角度、焊盘与网络、走线/过孔/铺铜、DRC。通用模板见
`cases/case2_gnss_v69_relayout/scripts/t12_diag.js`、`work_final_verify.js`、`work_dump_copper.js`。
门禁：统计数字与 DRC 结果落盘为 JSON（`evidence/`）。

### Step 2 — 原理图改版（仅当涉及换件/改网）
- 器件替换注意：不同封装/引脚集 `replace` 可能被拒 → 用 delete + create + 重新连线（wire）。
- 改完必须导出原理图 Protel2 网表，与目标逐脚核对。
- 参考：`cases/case1_gnss_v69_to_v615/scripts/`、`cases/case2_gnss_v69_relayout/scripts/t12_netlist_dump.js`、`t12_netlist_cmp.py`。

### Step 3 — PCB 同步与布局
- 坐标/旋转先算清：EDA 内部单位 mil；旋转角与封装局部坐标按实测焊盘校准；**底/顶面镜像规则不同，务必用焊盘实际坐标验证**（参考 `relayout_place.py`）。
- 移动器件后，原有线/过孔同网同步平移或进入重布流程。
- 常见硬约束：板外无器件；叠放器件焊盘正上方禁打孔；卡道/屏下禁布区清空；电源按芯片成簇。
- 门禁：新布局做重叠/越界/禁布区离线检查（参考 `cases/case2_gnss_v69_relayout/scripts/relayout_place.py`、`planner.py`）。

### Step 4 — 走线/过孔/铺铜
- 小改：改线/删线/补线 → 重灌 `pcb_PrimitivePour.rebuildAllCopperRegions()` → `pcb_Document.save()`。
- 大改：DSN → Freerouting（Java 25）→ SES 内嵌 `new File([...])` 导入 → 过孔统一 0.6/0.3 mm → 建/重灌铺铜 → 剩余 NC 用离线 A* 补（参考 `astar_eda.py`、`make_final_v3.py`、`work_apply_final_edits.js`）。
- 门禁：不要只看 `ok:true`；**每批修改后立刻 save + 重开验证**，并把回滚点 `.epcb2` 存好。

### Step 5 — 独立验证（机器判，不听口头）
必须同时满足：
1. **DRC 清零**：新开无头会话（或重新打开工程）跑 `pcb_Drc.checkDetailed()` → `total == 0`、无 NC；
2. **网表逐脚**：原理图与 PCB 各导出 Protel2 网表 → 
   ```bash
   python tools/verify_revision.py netlist-diff sch.protel pcb.protel --json diff.json --md diff.md
   # exit 0 且 net_pin_diffs=[]、only_*_pins=[]；exit 1 必须查清每一处差异
   ```
3. **DRC 报告**：
   ```bash
   python tools/verify_revision.py drc-report evidence/drc_final.json --json drc.json --md drc.md
   ```
4. 需要时重渲染看图、导 Gerber 复核（本仓库 Case 2 的 `render_exact.py` 直接解析 `.epcb2` 只读渲染）。
> 反例校验：故意改坏一处（如删一个网表引脚）必须能被检出（见 `cases/case3_verify_cli/` T2）。

### Step 6 — 交付与记录
- 输出：成品工程快照、变更记录（改前/改后对比、每步验证结果、已知限制）、证据目录（DRC/网表/报告/必要渲染）。
- 提交前跑：`python cases/case3_verify_cli/run_case.py` → `ALL PASS`；`git status` 干净。
- 未验证/未做的事如实写（如“未打样/未上电实测”“某优化未做”）。

## 4. 常见异常与处理（反复踩过的坑）

| 现象 | 原因 / 处理 |
|---|---|
| 无头第一次 DRC/铺铜报“主题消息在画布内没有相关订阅” | 没等文档就绪：`openDocument → waitForDocumentReady → activateDocument → sleep(1500ms+)` |
| 导入工程后大量 No Connection | 铺铜是空壳：`pcb_PrimitivePour.rebuildAllCopperRegions()` 重灌再 save |
| `pcb_PrimitivePad.modify/delete` 对器件焊盘不生效 | 焊盘由项目库封装源决定：`lib_Footprint.openInEditor → getDocumentSource → 改 PAD 记录 → updateDocumentSource → closeDocument` |
| 重导入 SES 后图元 ID 全变 | 删除按几何坐标/网络匹配，不要依赖旧 ID |
| `netlistComparison` 报一堆假差异 | 以 **Protel2 逐脚比对**（`tools/verify_revision.py netlist-diff`）为准，不信该接口 |
| FR 漏线/跨区线漏布（如 USB_DM） | 多跑几轮挑最好结果；漏线用离线 A* 补；每轮验证 DRC/网表 |
| SMD 圆角/焊盘 0.02~0.05mm 差触发间距违规 | 改封装源时按原厂几何补圆角（EDA `radius` 单位 = 较小边/200） |
| 改完 DRC 0 但网表变了 | 先过 Step 5 网表门禁才算完成；DRC 0 不是充分条件 |
| 铺铜被新线割断、NC 不为 0 | 补过孔落主平面/连接断岛，必须重新验证 NC=0 与 GND 连通 |

## 5. 安全与协作红线
- **先备份再改**；每次改板保留可回滚的 `.epcb2`/工程快照，并在报告里写回滚点。
- **不要 `git push --force`**；不要提交备份、日志、个人路径、未验证的结论。
- 需要外部操作（下单、发布、改公共仓库）先征得用户确认；用户说“只读/诊断”时绝不顺手改文件。
- 结论必须能指到证据文件（命令、JSON 数字、报告）；写不出证据的就标“推断/待验证”。

## 6. 多 Agent 接力协议（可选但推荐）
本仓库真实案例由 3 个 Agent 宿主（WorkBuddy / DeepSeek Harness / 千问办公，模型均为 DeepSeek-V4.1-Flash）协作完成，靠的就是文件协议：
- `01_当前状态.md`（唯一现状）、`02_任务看板.md`（认领）、`03_工作日志.md`（只追加）、`08_全量知识交接手册`（§11.2 追加式隐性知识）、`lock.py`（写锁 + 释放前强制写精华笔记占位检查）。
- 没有该协作台时，最小替代：`WORKLOG.md` 只追加 + 工程快照 + 每步证据 JSON。
- 真实记录见 [`docs/model-compatibility.md`](docs/model-compatibility.md)。

## 7. 已知边界（诚实声明）
- 更完整的边界/负对照/踩坑见 [`docs/limitations-and-negative-results.md`](docs/limitations-and-negative-results.md)；离线自测会跑 2 个故意做错的反例（删网表引脚、注入 DRC 违规），**必须能抓住才算校验器有效**。
- 本 Skill 是**有门禁的工作流 + 确定性校验工具**，不是“一句话全自动画板”：需求拆解、器件选型、布局取舍、原理图改网仍需 Agent 依工程实际判断。
- Case 1/2 的过程脚本部分固定了本机路径/依赖前序状态，作为**可复核样例**；通用验证请用 `tools/verify_revision.py` 与 `tools/run_work.py`。
- `verify_revision.py` 不做“网络改名但拓扑等价”的识别、不做有意差异白名单；`drc-report` 只归一化结果，不替代 EDA 实机 DRC。
- 尚未打样/上电实测；请在投板前自行复核原理图与制造文件。
