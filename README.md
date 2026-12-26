# EDA Revision Agent

**AI-driven incremental revision for EasyEDA Pro / JLCEDA Pro (嘉立创EDA专业版) projects**
Schematic → PCB revision via `lceda-pro` CLI, with netlist & DRC verification.

**参赛话题：#嘉立创EDA AI生态热身赛**

> 作者：**by Windward**（by 风而上）
> 状态：**真实案例已跑通 2 个（Case 1 · DRC 0；Case 2 · 横卧重排 + T12 布局改造 · DRC 0）**；通用 CLI / Skill 封装进行中

---

## 1. 这个项目解决什么问题

硬件项目改版（换屏、换器件、降本换型、换主控、删功能）时，最常见的做法是在嘉立创EDA里手工改：

1. 在原理图里删掉旧器件、放新器件、重新连线、改网络名；
2. 同步到 PCB：删器件、放新器件、挪位置、换层、旋转、翻面；
3. 跟着改走线、补过孔、重灌铺铜；
4. 再导出网表逐脚核对，跑 DRC / 看未连接；
5. 最后整理改版记录。

这一整套很费时间，而且最容易漏改——少连一根线、焊盘脚号对不上、旧网络残留，都要到打板回来才发现。

**EDA Revision Agent** 的目标是让 AI Agent（基于 [easyeda-cli](https://github.com/easyeda/easyeda-cli-skill) 技能）在 `.eprj3` 工程上完成增量改版，并留下可复核的证据（改版差异清单、网表逐脚比对、DRC 结果）。

## 2. 已验证的真实成果（Case 1 / Case 2）

### Case 1 · 原生 V69 → V6.15（13P 原屏）回填 + DRC 清零

> 2026-12-25 · 嘉立创EDA专业版 4.1.128（`lceda-pro` CLI，headless）

一块真实 6 层 GNSS 追踪板（ESP32-S3-WROOM-1U + ML307C 4G + GNSS + LSM6DSV16X + MMC5983MA + 13P 裸屏）：
在**原生**嘉立创EDA工程 `GNSS_Board_V69` 内，回填到 V6.15（13P 原屏）版本并清零 DRC。

| 项目 | 结果 |
|---|---|
| 器件 / 焊盘 | 128 件 / 529 焊盘 |
| 走线 / 过孔 / 铺铜 | 951 段 / 154 孔（148 + 6 颗 GND 缝合孔）/ 4 块 |
| 网表 | 83 网，与 V6.15 逐脚一致（仅 3 项已知有意差异） |
| DRC（重开复验） | **total 0**：间距 0 / 未连接 0 / 网表错误 0（规则 0.1 mm） |
| 成品工程 | [`cases/case1_gnss_v69_to_v615/project/gnss_board_v69.eprj3`](cases/case1_gnss_v69_to_v615/project/gnss_board_v69.eprj3) |
| 案例说明与证据 | [`cases/case1_gnss_v69_to_v615/README.md`](cases/case1_gnss_v69_to_v615/README.md) |

**本次实测的关键技术点：**

- 原理图批量换器件（35 颗 0603 电阻→0402、Q1→AO3401A、SW1/SW2-4、L2、10 颗测试点、BT 电池焊盘）；
- PCB 坐标/朝向校准 + 走线/过孔/铺铜整体移植；
- 发现并绕过无头会话限制：`pcb_PrimitivePad.modify/delete` 对器件焊盘不落盘 → 改为**改写项目库封装源**（`lib_Footprint.openInEditor → getDocumentSource → 修改 PAD 记录 → updateDocumentSource`），并按 KiCad 几何补齐圆角比例；
- J5 封装按 HYCW106-TF09-170B 落位；为 6 个孤立 GND 焊盘补缝合过孔。

完整工程、脚本、原始返回都在 `cases/case1_gnss_v69_to_v615/`。

### Case 2 · 同一块板的横卧重排 + T12 布局/丝印/传感器修正 + DRC 清零

> 2026-12-27 · 同一原生工程（V69 基线，券合规路线）· 同一块 6 层 GNSS 板

| 项目 | 改前（V69 竖版基线） | 改后（Case 2 终态） |
|---|---|---|
| 尺寸（OUTLINE） | 36.1 × 80.3 mm | **72.0 × 36.1 mm**（横卧；OUTLINE 多段线，清掉旧 84.1 mm 残线） |
| 器件 / 焊盘 | 128 件 / 529 焊盘 | **125 件 / 524 焊盘** |
| 走线 / 过孔 / 铺铜 | 951 段 / 154 孔 / 4 块 | **1638 段 / 254 孔 / 4 块** |
| 网络 | 83 网 | **80 网**（Protel2 原理图↔PCB 392 脚逐脚 0 差异） |
| DRC（重开复验） | total 0 | **total 0**：间距 0 / 未连接 0（规则 0.1 mm） |
| 成品工程 | — | [`cases/case2_gnss_v69_relayout/project/gnss_board_v69.eprj3`](cases/case2_gnss_v69_relayout/project/gnss_board_v69.eprj3) |
| 案例说明与证据 | — | [`cases/case2_gnss_v69_relayout/README.md`](cases/case2_gnss_v69_relayout/README.md) |

**本次实测的关键技术点：**

- 原理换件（LED4→WS2812B-2020-V6、J5→SH-TF-01A、L2→XFL4020-222MEB、+C39 等）后按横卧重排 125 件；再按用户 6 条要求做 T12：U1 原地转 180°（天线端朝外）、TP1~7 移出按键下方到同面空旷区、LED1~4 靠右板边、U12/U13 移到右下安静区（距 L2 由 6.2/9.4 mm → ≈52/59 mm）、OUTLINE 84.1→72.0、125/125 位号角度与器件对齐；
- 布线：Freerouting 2.6.0（Java 25，`-mp 12 -mt 2 --router.optimizer.enabled=false`）→ 内嵌 SES 导入 → 重灌 4 铺铜 → 用自写离线 **A***（6 层 0.25 mm 栅格）分三步清掉 14 条间距 + 26 条 NC（13 个未布通网络），含通孔焊盘跨层 / EP 多边形 bbox / 定位孔障碍建模；
- 验证：重开无头工程 DRC total 0；Protel2 网表 80 网逐脚 0 差异；EDA 原生导出 Gerber（含 6 层铜/钻孔）。
- 关键坑：EDA `Line` API 删不掉 OUTLINE 层旧线（改 epcb2 文本并备份）；POLYGON 焊盘 DRC 按 bbox 判；通孔焊盘跨层、定位孔半径要按实际 FILL 算；新走线会切断靠铺铜的 GND 连接（需补过孔落主平面）。

完整工程、脚本、原始返回都在 `cases/case2_gnss_v69_relayout/`。

## 3. 工作流（目标形态）

```
旧工程 .eprj3 + 改版需求
        │
        ▼
[1] 解析旧工程（原理图 / PCB / BOM / 网表）
        │  → 输出改版差异清单（ECO）
        ▼
[2] 原理图改版：删/增器件、改网络、改参数（lceda-pro CLI + JS API）
        │
        ▼
[3] PCB 同步：器件增删、挪位/旋转/换层/翻面，走线/过孔/铺铜更新
        │
        ▼
[4] 重灌铺铜 rebuildAllCopperRegions
        │
        ▼
[5] 验证：网表逐脚比对 + pcb_Drc 复验 + 未连接检查
        │
        ▼
改版记录 + 可打样工程 / Gerber
```

> 当前状态：Case 1 已按上述 5 步完整走通一次（人工/Agent 驱动脚本）；第 [1] 步的一键化解析、ECO 自动生成与 Skill 封装仍在补齐。

## 4. 仓库结构

```
eda-revision-agent/
├── README.md
├── LICENSE
├── docs/
│   ├── target-acceptance.md      # 目标验收表（逐条状态 + 证据）
│   ├── model-compatibility.md    # 模型兼容性实测记录
│   └── submission.md             # 报名/作品信息填写稿 + 视频脚本
├── cases/
│   ├── README.md
│   ├── case1_gnss_v69_to_v615/   # ✅ 实测案例 1（成品工程 + 证据 + 脚本）
│   └── case2_gnss_v69_relayout/  # ✅ 实测案例 2（横卧重排 + T12 布局改造 + DRC 0）
└── tools/
    ├── README.md
    └── run_work.py               # 无头执行 JS 的封装
```

## 5. 安装与运行

前置条件：

- 嘉立创EDA专业版（`lceda-pro`）4.1.128（本次验证版本；CLI 随桌面客户端自带）
- Python 3
- AI Agent 宿主（本次实测为 WorkBuddy）

重跑 Case 1 最终校验（不改工程）：

```bash
# 先把 tools/run_work.py 顶部 EXE 改为你的 lceda-pro.exe 路径
python tools/run_work.py \
  cases/case1_gnss_v69_to_v615/project \
  cases/case1_gnss_v69_to_v615/scripts/work_final_verify.js \
  verify_result.json
```

预期：`drc.total = 0`，`comps=128, pads=529, lines=951, vias=154, pours=4`。
也可以直接双击 `project/gnss_board_v69.eprj3` 用嘉立创EDA专业版打开查看。

> `scripts/` 其余脚本是本次修改过程脚本（部分固定了路径/依赖现场），复跑前先备份 `project/`，或直接使用成品工程。

## 6. 测试案例

| 编号 | 案例 | 验证点 | 状态 |
|---|---|---|---|
| Case 1 | 原生 V69 → V6.15(13P)：换器件 + 布局/走线回填 + 网表/DRC | 网表 83 网一致、DRC total 0 | ✅ 已实测（2026-12-25） |
| Case 2 | 同一板横卧重排（72×36.1）+ T12 布局/旋转/丝印/传感器修正 + Freerouting+A* 重布 + DRC 0 | 尺寸/旋转/位号角度正确，网表 80 网 0 差，DRC total 0 | ✅ 已实测（2026-12-27） |
| Case 3 | （待补）一键网表比对 + DRC 报告 CLI | 差异 0，输出可读报告 | ⬜ 规划中 |

验证对象：在研 6 层 GNSS 追踪板（本仓库公开其设计快照；**尚未打样/上电实测**）。
详见 [`cases/README.md`](cases/README.md)。

## 7. 目标验收表

见 [`docs/target-acceptance.md`](docs/target-acceptance.md)（已按实际完成情况更新状态）。

## 8. 模型兼容性

目前仅实测 1 家：

| 厂商 | 模型 | 宿主 | 测试案例 | 结果 |
|---|---|---|---|---|
| DeepSeek | DeepSeek-V4.1-Flash | WorkBuddy Agent | Case 1（2026-12-25） | 完成整轮回填与复验，DRC total 0 |

其它厂商/模型尚未实测，不列入已验证明细。记录见 [`docs/model-compatibility.md`](docs/model-compatibility.md)。

## 9. 许可

MIT，详见 [LICENSE](LICENSE)。Copyright (c) 2026 by Windward (风而上).
