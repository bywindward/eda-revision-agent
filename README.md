# EDA Revision Agent

**AI-driven incremental revision for EasyEDA Pro / JLCEDA Pro (嘉立创EDA专业版) projects**
Schematic → PCB revision via `lceda-pro` CLI, with netlist & DRC verification.

**参赛话题：#嘉立创EDA AI生态热身赛**

> 作者：**by Windward**（by 风而上）
> 状态：**开发中**（立项 / 仓库初始化阶段）

---

## 1. 这个项目解决什么问题

硬件项目改版（换屏、换器件、降本换型、换主控、删功能）时，最常见的做法是在嘉立创EDA里手工改：

1. 在原理图里删掉旧器件、放新器件、重新连线、改网络名；
2. 同步到 PCB：删器件、放新器件、挪位置、换层、旋转、翻面；
3. 跟着改走线、补过孔、重灌铺铜；
4. 再导出网表逐脚核对，跑 DRC / 看未连接；
5. 最后整理改版记录。

这一整套很费时间，而且最容易漏改——少连一根线、焊盘脚号对不上、旧网络残留，都要到打板回来才发现。

**EDA Revision Agent** 目标是让 AI Agent（基于 [easyeda-cli](https://github.com/easyeda/easyeda-cli-skill) 技能）在 `.eprj3` 工程上自动完成这套增量改版流程，并留下可复核的证据（改版差异清单、网表逐脚比对、DRC 结果）。

## 2. 工作流（目标形态）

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

## 3. 仓库结构

```
eda-revision-agent/
├── README.md                 # 本文件
├── LICENSE                   # MIT
├── docs/
│   └── target-acceptance.md  # 目标验收表（对照立项目标逐条验收）
├── cases/                    # ≥3 个可运行测试案例（开发中）
├── tools/                    # CLI 封装 / 脚本 / Skill（开发中）
└── .gitignore
```

## 4. 安装

> 开发中，安装步骤完成首版后补充。

前置条件：

- 嘉立创EDA专业版（`lceda-pro`）4.1.70+（推荐 4.1.118+，本机验证版本 4.1.128），CLI 随桌面客户端自带
- Python 3（脚本）
- 一个可用的 AI Agent 宿主（任选，支持 Skill/Workflow 的平台均可）

## 5. 运行命令

> 开发中，首版完成后在此补充每个测试案例的运行命令与预期结果。

## 6. 测试案例（计划 3 个）

| 编号 | 案例 | 验证点 | 状态 |
|---|---|---|---|
| Case 1 | 原理图删/换器件 + 改网络（如屏幕换型） | 原理图网表与目标网表逐脚一致；无残留旧网络 | 规划中 |
| Case 2 | PCB 器件挪位/旋转/翻面 + 走线同步 | 器件坐标/旋转/层正确；走线端点跟随；无悬空线 | 规划中 |
| Case 3 | 网表逐脚比对 + DRC 自动复验报告 | 网表差异为 0；DRC 违规/未连接数达标；输出可读报告 | 规划中 |

验证对象：一块在研的 6 层 GNSS 追踪板（未公开、未打样，仍有少量改版在进行）。

## 7. 目标验收表

见 [`docs/target-acceptance.md`](docs/target-acceptance.md)。

## 8. 模型兼容性

> 开发完成后补充：每家厂商的模型名称与版本、测试样例、预期结果、运行命令、实测记录。

## 9. 许可

MIT，详见 [LICENSE](LICENSE)。Copyright (c) 2026 by Windward (风而上).
