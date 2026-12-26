# 参赛/作品提交信息填写稿（2026-12-25）

> 用途：报名表「项目信息」各项复制用。只写已发生的事；没有的项明确标“待补”。

## 1. 表单逐项

| 字段 | 填写内容 |
|---|---|
| 赛道 | AI Agent 赛道 |
| 项目名称 | GNSS追踪板EDA改版Agent（嘉立创EDA） |
| 作品材料 | 公开仓库（README + `docs/` + Case 1 / Case 2 成品工程与证据）；如必须传附件，可上传仓库 ZIP（GitHub → Code → Download ZIP）或本文件导出的 PDF |
| GitHub 公开仓库地址 | https://github.com/bywindward/eda-revision-agent |
| 项目演示视频 | **待录制/待上传**（脚本与发布文案见下；上传后把链接填到这里） |
| 已验证的全球模型厂商 | **1 家：DeepSeek（DeepSeek-V4.1-Flash）**；其它厂商未实测，不填。详见 `docs/model-compatibility.md` |
| 确认话题 | README.md 已含原样话题 `#嘉立创EDA AI生态热身赛`；视频发布信息发布时务必原样带上同一话题（见下） |

## 2. 立项目标完成情况简述（≤2000 字，可直接粘贴）

【项目定位】
针对硬件改版中“原理图换件—同步PCB—改走线—重跑DRC”流程高度依赖手工、容易漏改的问题，开发基于嘉立创EDA专业版 CLI/JS API 的改版 Agent（EDA Revision Agent），在原生 .eprj3 工程内完成增量改版并产出可复核证据。

【已完成（截至2026-12-27）】
1. 打通无头闭环：lceda-pro open --headless → 会话内 JS 调用 sch_SourcePrimitiveComponent、sch_PrimitiveWire、pcb_PrimitiveComponent、pcb_PrimitiveLine/Via/Pour、rebuildAllCopperRegions、pcb_Drc 等 API → 保存并重开复验。
2. 真实整板案例 Case 1：6 层 GNSS 追踪板（ESP32-S3 + ML307C 4G + GNSS + IMU + 13P 裸屏）在原生 V69 工程内回填到 V6.15（13P）版。
   - 原理图：35 颗 0603 电阻换为 0402 立创料号；Q1→AO3401A；SW1→卧贴 MSK-12C02；SW2–4→TS-1140SP 并补接线；L2→VLS6045EX-1R5N-H；10 颗测试点→PG-F13653-0103T；新增 BT1/BT2 电池焊盘。
   - PCB：128 件 / 529 焊盘按 V6.15 坐标与朝向摆放；移植 951 段走线、154 个过孔（含 6 颗 GND 缝合孔）、4 块铺铜；重灌铺铜并重开复验，DRC total = 0（间距 0 / 未连接 0 / 网表错误 0，0.1mm 规则）。
   - 网表：83 个网络与 V6.15 基准逐脚一致，0 处意外差异（仅 BT1/BT2 新焊盘及 J5 12/13 假焊盘 3 项有意差异）。
3. 关键技术突破：无头会话中 pcb_PrimitivePad.modify/delete 对器件焊盘不落盘；改为改写项目库封装源（lib_Footprint.openInEditor → getDocumentSource → 修改 PAD 记录的坐标/尺寸/角度/圆角 → updateDocumentSource），对齐 27 个封装并补齐圆角比例，消除封装几何差异造成的成批间距违规；J5 封装按 HYCW106-TF09-170B 落位；为 6 个孤立 GND 焊盘补缝合过孔。
4. 交付物：成品原生 EDA 工程（可直接用嘉立创EDA专业版打开）、器件改动清单、Protel 网表与比对报告、DRC 原始验证结果、过程脚本，均放在公开仓库 cases/case1_gnss_v69_to_v615/ 下。
5. 真实整板案例 Case 2（2026-12-27）：同一原生工程由竖版 36.1×80.3 改为横卧 72.0×36.1（125 件/524 焊盘/1638 线/254 孔/4 铺铜/80 网），并按用户 6 条要求做 T12 布局修正：U1 原地转 180° 使天线端朝外、TP1~7 移出按键下方到同面空旷区、LED1~4 靠右板边（LED4=WS2812B-2020）、U12/U13 移右下安静区（距 L2 由 6.2/9.4 mm→≈52/59 mm）、OUTLINE 84.1→72.0、125/125 位号角度与器件对齐；Freerouting + 自写离线 A* 分三步清掉 14 条间距 + 26 条未连接（13 个未布通网络）；重开复验 DRC total 0，Protel2 网表 80 网 392 脚逐脚 0 差异，并原生导出 Gerber。证据在 cases/case2_gnss_v69_relayout/ 下。

【当前未完成/如实说明】
- 3 个可运行测试案例目前完成 2 个（Case 1 回填换件、Case 2 横卧重排+T12 布局改造）；Case 3（一键网表比对 + DRC 报告 CLI）及一键化 CLI/Agent Skill 封装待补。
- 演示视频待录制；板子目前完成 EDA 设计与 DRC 验证，尚未打样/上电实测。
- 模型实测仅 1 家：DeepSeek DeepSeek-V4.1-Flash（WorkBuddy Agent）；其它厂商未测，不虚报。

## 3. 演示视频脚本（建议 4–5 分钟）

> 发布前先录屏 + 旁白；画面里保留话题字幕。

| 时间 | 画面 | 旁白要点 |
|---|---|---|
| 0:00–0:30 | 标题页（项目名 + 话题） | 硬件改版靠手工容易漏改；我们做 EDA Revision Agent |
| 0:30–1:10 | 嘉立创EDA专业版打开 `cases/case1_gnss_v69_to_v615/project/gnss_board_v69.eprj3` | 原生 V69 工程改出的 6 层 GNSS 板，13P 原屏，成品可直接打开 |
| 1:10–2:00 | 原理图 p1/p2 与 BOM 清单 | 35 颗电阻 0603→0402、Q1/SW/L2/TP 换型，BT1/BT2 电池焊盘 |
| 2:00–2:50 | PCB 3D/2D 全貌，放大 J5、U1、L2 | 128 件/529 焊盘/951 线/154 孔/4 铺铜；J5 按 HYCW106-TF09-170B |
| 2:50–3:40 | 终端跑 `work_final_verify.js`，展示 JSON | `drc.total = 0`，间距/未连接/网表错误均为 0；重开复验一致 |
| 3:40–4:20 | 异常处理示意（焊盘不落盘→改封装源；圆角半径） | 讲清踩坑与关键突破，不夸大 |
| 4:20–5:00 | 仓库页面 + 完成度/不足 + 结束页（话题） | 已完成 Case 1，其余案例/视频/打样待补；感谢观看 |

## 4. 视频发布信息模板（话题须原样出现）

**标题：**
`GNSS追踪板EDA改版Agent｜原生嘉立创EDA回填 V6.15·DRC 清零 #嘉立创EDA AI生态热身赛`

**简介：**
```
项目仓库：https://github.com/bywindward/eda-revision-agent
演示 EDA Revision Agent 在真实 6 层 GNSS 追踪板上的改版案例：基于嘉立创EDA专业版 CLI/JS API，在原生 .eprj3 工程内完成换器件、布局与走线回填；网表 83 网逐脚一致，重开复验 DRC total = 0。
#嘉立创EDA AI生态热身赛
```

**发布检查清单：**
- [ ] 视频标题或简介中**原样**包含 `#嘉立创EDA AI生态热身赛`
- [ ] GitHub README.md 中**原样**包含 `#嘉立创EDA AI生态热身赛`（已含）
- [ ] 仓库可见性 = Public（提交前检查页面未登录可访问）
- [ ] 视频链接回填表单「项目演示视频」
