# 高精度 GNSS 模块定位板 · EDA Revision Agent

[![CI](https://github.com/bywindward/eda-revision-agent/actions/workflows/ci.yml/badge.svg)](https://github.com/bywindward/eda-revision-agent/actions/workflows/ci.yml)

> **一块以高精度 GNSS 模块为核心的真实 6 层定位板 + 让 AI Agent 在嘉立创EDA专业版里完成可验证的改版：原理图改版 → PCB 同步 → 重排重布 → DRC 0 → 网表逐脚 0 差，每一步都有证据可查。**

嘉立创EDA「AI驱动硬件开发工具生态热身赛」参赛项目 · AI Agent 赛道 · `#嘉立创EDA AI生态热身赛`

**EDA Revision Agent** 面向嘉立创EDA专业版（EasyEDA Pro）的 `.eprj3` 工程，基于官方 `lceda-pro` CLI / API 做增量改版（换器件、换屏、挪位、旋转、重排、补线、重灌铺铜），并产出改版差异清单、网表逐脚比对与 DRC 复验结果——每个结论都能对应到工程文件与可重跑的命令。

> 作者：**Windward**（by 风而上） · 通用 Agent Skill 见根目录 [`SKILL.md`](SKILL.md)
> 进展：Case 1（V69 → V6.15 回填，DRC 0）· Case 2（横卧重排 + T12/R2/R3 布局与布线优化，DRC 0）· Case 3（网表逐脚比对 + DRC 报告 CLI）均已跑通。
> 多 Agent 协同：AI-A（WorkBuddy）＋ AI-B（DeepSeek Harness）＋ AIC（千问办公），同一模型 DeepSeek-V4.1-Flash 在 3 个宿主间接力完成本工程（见 §8）。

## 板载核心：高精度 GNSS 模块 E108-GN07IS

这块板最重要的特点就是 **U5 高精度 GNSS 模块——亿佰特 E108-GN07IS**：双频多模（BDS / GPS / GLONASS / Galileo / QZSS / SBAS），标称定位精度 **0.5 m**，内置 IMU 组合导航，支持 AGPS（首次定位 1.5 s、冷启动 28 s、热启动 1.0 s），带 1PPS 秒脉冲输出。围绕它，板上配置了六轴 IMU、三轴磁力计、4G Cat.1、ESP32-S3-WROOM-1U 等器件，组成一块 6 层、72.0 × 36.1 mm 的 9 轴高精度定位终端板。

| 功能 | 器件 | 关键参数 |
|---|---|---|
| **高精度定位（核心）** | 亿佰特 **E108-GN07IS**（U5，24P） | 双频多模 GNSS（BDS / GPS / GLONASS / Galileo / QZSS / SBAS）；标称定位精度 **0.5 m**；内置 IMU 组合导航；支持 AGPS（首次定位 1.5 s）、冷启动 28 s、热启动 1.0 s；1PPS 输出 |
| 六轴 IMU（陀螺仪 + 加速度计） | ST **LSM6DSV16X**（U12） | 三轴陀螺仪 + 三轴加速度计，高精度低噪声 MEMS IMU，可用于姿态解算与 GNSS/INS 融合 |
| 三轴磁力计 | **MMC5983MA**（U13） | 18-bit 分辨率，与 IMU 组成 9 轴 AHRS / 电子罗盘 |
| 4G 蜂窝 | 中移 OneMO **ML307C-DC-CN**（U8，LCC 109 脚） | LTE Cat.1 模组，外接 SIM 卡座 |
| 主控 | **ESP32-S3-WROOM-1U-N16R8**（U1） | 双核 240 MHz，WiFi + BLE 5，16 MB Flash + 8 MB PSRAM |
| 显示 / 存储 / 交互 | ST7735S 13P 裸屏（U11）、TF 卡座 J5（SH-TF-01A）、USB Type-C、TP4057 锂电充电、电池座 U4、3 个按键、4 路 LED（含 WS2812B-2020）、10 个测试点 | 6 层板 / 4 块铺铜 / 80 个网络 / 392 个网表引脚，0.1 mm 间距 DRC 全过 |

### 30 秒快速验证（不需要嘉立创EDA、不需要 API Key）

```bash
git clone https://github.com/bywindward/eda-revision-agent.git
cd eda-revision-agent
python cases/case3_verify_cli/run_case.py     # 7 项全过（含 2 个注入缺陷负对照）→ RESULT: ALL PASS
```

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
| 尺寸（OUTLINE） | 36.1 × 80.3 mm | **72.0 × 36.1 mm**（R9 终态；横卧；R7 起 TF 卡槽开口朝底边外、SIM 移到 TF 右侧，板长再缩 2 mm） |
| 器件 / 焊盘 | 128 件 / 529 焊盘 | **117 件 / 520 焊盘**（TP1~10 已删除，新增 Q7/Q8 两颗 2N7002 电平隔离管） |
| 走线 / 过孔 / 铺铜 | 951 段 / 154 孔 / 4 块 | **1362 段 / 265 孔 / 4 块**（R10 终态；全板 0 个 90° 拐角） |
| 网络 | 83 网 | **82 网**（Protel2 原理图↔PCB 390 脚逐脚 0 差异） |
| DRC（重开复验） | total 0 | **total 0**：间距 0 / 未连接 0（规则 0.1 mm） |
| 成品工程 | — | [`cases/case2_gnss_v69_relayout/project/gnss_board_v69.eprj3`](cases/case2_gnss_v69_relayout/project/gnss_board_v69.eprj3) |
| 案例说明与证据 | — | [`cases/case2_gnss_v69_relayout/README.md`](cases/case2_gnss_v69_relayout/README.md) |

**嘉立创EDA 3D 预览实拍**（`lceda-pro` 4.1.128 原生 3D 预览无头只读导出，非外部建模）：

| 正面 F（模组面：4G 左 / ESP32 中 / GNSS 右） | 背面 B（屏幕面：13P 屏座 / 三键 / USB-C / TP） |
|---|---|
| ![3D front](cases/case2_gnss_v69_relayout/evidence/pcb_3d_front.png) | ![3D back](cases/case2_gnss_v69_relayout/evidence/pcb_3d_back.png) |

> 原图与采集脚本：`cases/case2_gnss_v69_relayout/evidence/pcb_3d_{front,back}.png`、`scripts/capture_3d.js`（`openPcb3DPreview → setCamera → getCurrentRenderedAreaImage`，只读临时副本）。

**本次实测的关键技术点：**

- 原理换件（LED4→WS2812B-2020-V6、J5→SH-TF-01A、L2→XFL4020-222MEB、+C39 等）后按横卧重排 125 件；再按用户 6 条要求做 T12：U1 原地转 180°（天线端朝外）、TP1~7 移出按键下方到同面空旷区、LED1~4 靠右板边、U12/U13 移到右下安静区（距 L2 由 6.2/9.4 mm → ≈52/59 mm）、OUTLINE 84.1→72.0、125/125 位号角度与器件对齐；
- 布线：Freerouting 2.6.0（Java 25，`-mp 12 -mt 2 --router.optimizer.enabled=false`）→ 内嵌 SES 导入 → 重灌 4 铺铜 → 用自写离线 **A***（6 层 0.25 mm 栅格）分三步清掉 14 条间距 + 26 条 NC（13 个未布通网络），含通孔焊盘跨层 / EP 多边形 bbox / 定位孔障碍建模；
- 验证：重开无头工程 DRC total 0；Protel2 网表 82 网 390 脚逐脚 0 差异；EDA 原生导出 Gerber（含 6 层铜/钻孔）。
- 设计审计后的增量优化（R2/R3，均在 DRC 0 + 网表 0 差下完成并推送）：电源主干 209 段原位加宽（VSYS/BAT+/3V3/VUSB/VBUS 12~32 mil）；去耦电容移到对应引脚旁（U1.pin2 / U8.42-43 / U12 / U13）；L2 移到 U3 正下方、SW 线加粗；屏幕背面禁布（C9/C10/C11/C25 迁到屏框外顶条带，LED2_A 改道）；C30/Q3/R27/R28/R32 屏边微调。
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

> 当前状态：Case 1 / Case 2 已按上述 5 步完整走通（人工/Agent 驱动脚本）；Case 3 已提供**一键网表逐脚比对 + DRC 报告 CLI**（`tools/verify_revision.py`，零第三方依赖、可离线运行）；通用 Agent Skill 见根目录 [`SKILL.md`](SKILL.md)；第 [1] 步的一键化解析与 ECO 自动生成仍待补齐。

## 4. 仓库结构

```
eda-revision-agent/
├── README.md
├── SKILL.md                      # 通用 Agent Skill（工作流 + 门禁 + 异常处理 + 边界）
├── LICENSE
├── .github/workflows/ci.yml      # 离线 CI：编译 + Case 3 自测（含负对照）
├── docs/
│   ├── target-acceptance.md      # 目标验收表（逐条状态 + 证据）
│   ├── model-compatibility.md    # 模型兼容与多宿主协同记录
│   ├── limitations-and-negative-results.md  # 边界 / 负对照 / 踩坑与负结果
│   └── submission.md             # 报名/作品信息填写稿 + 视频脚本
├── cases/
│   ├── README.md
│   ├── case1_gnss_v69_to_v615/   # ✅ 实测案例 1（成品工程 + 证据 + 脚本）
│   ├── case2_gnss_v69_relayout/  # ✅ 实测案例 2（横卧重排 + T12/R2/R3 布局优化 + DRC 0）
│   └── case3_verify_cli/         # ✅ 实测案例 3（网表逐脚比对 + DRC 报告 CLI，含自测）
└── tools/
    ├── README.md
    ├── run_work.py               # 无头执行 JS 的封装
    └── verify_revision.py        # 零依赖验证 CLI：netlist-diff / drc-report
```

## 5. 安装与运行

前置条件：

- 嘉立创EDA专业版（`lceda-pro`）4.1.128（本次验证版本；CLI 随桌面客户端自带）
- Python 3（`tools/verify_revision.py` 零第三方依赖）
- AI Agent 宿主：任何能读 `SKILL.md` 并运行本地命令的 Agent 均可；本项目实测宿主为 WorkBuddy、DeepSeek Harness、千问办公（模型均为 DeepSeek-V4.1-Flash）

**作为 Agent Skill 使用**：把本仓库加入你的 Agent 的 skills 目录（或直接把根目录 [`SKILL.md`](SKILL.md) 作为工作手册读给 Agent），按其中 Step 0~6 执行与验收。核心命令：

```bash
python cases/case3_verify_cli/run_case.py                 # 离线自测，应输出 ALL PASS
python tools/verify_revision.py netlist-diff sch.protel pcb.protel --md diff.md
python tools/verify_revision.py drc-report evidence/drc_final.json --md drc.md
```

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
| Case 2 | 同一板横卧重排（竖版→72×36.1，R10 终态：TF 开口朝外/SIM 右置/SW1 朝外/0 直角；天线座与模组留距、屏下清空、磁力计远离电感、LED4/C39 改 VSYS、4G_BOOT/RESET 经 Q7/Q8 MOS 桥接 IO40/IO42）+ DRC 0 | 尺寸/旋转/位号角度正确，网表 82 网 390 脚 0 差，DRC total 0 | ✅ 已实测（2027-01-01 R10 终态） |
| Case 3 | 一键网表比对 + DRC 报告 CLI（`tools/verify_revision.py`）：Protel2 逐脚比对 + 多种 DRC JSON 归一化 | Case 2 真网表 82 网/390 脚 0 差；注入缺陷（删 J5-2）能检出；Case 1/2 DRC 报告 total 0 | ✅ 已实测（2026-12-30） |

验证对象：在研 6 层 GNSS 追踪板（本仓库公开其设计快照；**尚未打样/上电实测**）。
详见 [`cases/README.md`](cases/README.md)。Case 3 可离线一键自测：

```bash
python tools/verify_revision.py netlist-diff cases/case3_verify_cli/inputs/case2_sch.protel.txt \
    cases/case3_verify_cli/inputs/case2_pcb.protel.txt --md diff.md
python tools/verify_revision.py drc-report cases/case2_gnss_v69_relayout/evidence/drc_final.json
python cases/case3_verify_cli/run_case.py     # 7 项全过 → RESULT: ALL PASS（2 项为注入缺陷负对照）
```

## 7. 目标验收表与边界

- 目标验收表见 [`docs/target-acceptance.md`](docs/target-acceptance.md)（已按实际完成情况更新状态）。
- **已知边界、负对照与负结果**见 [`docs/limitations-and-negative-results.md`](docs/limitations-and-negative-results.md)：DRC 0 不等于充分、未打样/未上电、校验器负对照（删 J5-2 / 注入 1 条违规必须被抓）、多厂商基准未做等，均如实列明。

## 8. 模型兼容性与多 Agent 协同

### 8.1 多 Agent / 多平台协同开发（真实交付记录：同一模型，3 个宿主）

本项目的三个真实案例不是单一 Agent 一次性生成的，而是 **3 个不同宿主/平台的 AI Agent（底层模型均为 DeepSeek-V4.1-Flash）在同一个协作台（`AI协作台/`，写锁 + 交接文档 + 追加式知识库）里接力完成**：

| 署名 | 宿主 / 平台 | 模型 | 实际承担的工作 | 证据 |
|---|---|---|---|---|
| **AI-A** | WorkBuddy Agent | DeepSeek-V4.1-Flash | 协作规则与写锁、知识交接手册、Case 1 原生 V69→V6.15(13P) 回填与 DRC 0、精确渲染脚本 `render_exact.py`、Case 3 校验 CLI、SKILL.md 与文档 | 本仓库 Case 1、`tools/verify_revision.py`、`cases/case3_verify_cli/`、`SKILL.md`；`AI协作台/03_工作日志.md` |
| **AI-B** | DeepSeek Harness | DeepSeek-V4.1-Flash | KiCad 母版 V6.20/V6.21 电气体检与修复（GND 缝合孔、丝印/courtyard、主干加粗）、把 KiCad V6.21 导入为立创EDA原生工程（为 V69 券合规路线铺路） | `AI协作台/03_工作日志.md` 2026-12-19 各条、`GNSS_Board/_lab/eda/` 导入脚本 |
| **AIC** | 千问办公 | DeepSeek-V4.1-Flash | T12 横卧布局改造（U1 转 180°、TP/LED/传感器挪位、OUTLINE 84.1→72、位号角度对齐）、Freerouting+A* 重布清零 DRC、R2/R3 设计审计优化、Case 2 成品与证据提交 | 本仓库 Case 2、`docs/target-acceptance.md`、`AI协作台/03_工作日志.md` 2026-12-27 各条、`AI协作台/08_全量知识交接手册_给任意AI.md` §11.2 |

> 说明：这是**真实工程接力记录**（同一模型、3 个不同宿主/平台各做一段，通过文件与锁交接），**不是**“多家模型厂商横向基准测试”；不把宿主数折算为已验证模型厂商数。

### 8.2 同任务模型兼容性实测

| 厂商 | 模型 | 宿主 | 测试案例 | 结果 |
|---|---|---|---|---|
| DeepSeek | DeepSeek-V4.1-Flash | WorkBuddy Agent | Case 1（2026-12-25） | 完成整轮回填与复验，DRC total 0 |

目前同一任务只实测了 DeepSeek 一家厂商（DeepSeek-V4.1-Flash）；其它厂商/模型在同一任务上的横向实测尚未完成，不列入已验证明细。项目历程中实际使用过的 **DeepSeek 同厂商模型版本共 4 个**（DeepSeek V4 Pro → V4.1 Flash → V4.1 Flash 1017 → DeepSeek Flash 1214，用户确认，未做同任务受控横向基准，不折算为多家厂商）。完整记录见 [`docs/model-compatibility.md`](docs/model-compatibility.md)。

### 8.3 给其他 Agent 的移植提示

- 本仓库的交付形态是 **CLI + JS 脚本 + 验证/证据链**（`lceda-pro` 无头调用），不绑定某个 Agent 宿主；
- 把 `AI协作台/` 的工作协议（写锁 `lock.py`、`03_工作日志.md` 追加、`08_全量知识交接手册` §11.2 精华笔记）一起带走，任何 Agent 都能按同样流程接力；
- 若要在更多模型上做横向基准，最小复现命令：`python tools/run_work.py <project> <scripts/work_final_verify.js> out.json`，判据见 `docs/model-compatibility.md`。

## 9. 许可

**Apache License 2.0**，详见 [LICENSE](LICENSE) 与 [NOTICE](NOTICE)。Copyright 2026 Windward (风而上)。

- 可自由使用、修改、分发、商用；须保留版权与许可声明（见 `NOTICE`），修改过的文件须注明已修改；
- 含明确的专利授权与专利报复条款（比 MIT 多一层保护），与 OSI 开源定义一致，符合本赛事「GitHub 公开仓库」要求；
- 历史说明：本仓库 2026-12-25 起的最初若干提交按 MIT 发布；自本提交起（含后续版本）改为 Apache-2.0。
