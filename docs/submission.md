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
| 已验证的全球模型厂商 | 同任务横向实测 **1 家：DeepSeek（DeepSeek-V4.1-Flash）**；项目历程实际使用过同厂商 **4 个模型版本**（DeepSeek V4 Pro → V4.1 Flash → V4.1 Flash 1017 → DeepSeek Flash 1214，不做同任务受控基准，不折算为多家厂商）；另有真实多 Agent 协同记录（WorkBuddy、DeepSeek Harness、千问办公，底层均为 DeepSeek-V4.1-Flash）。详见 `docs/model-compatibility.md` |
| 确认话题 | README.md 已含原样话题 `#嘉立创EDA AI生态热身赛`；视频发布信息发布时务必原样带上同一话题（见下） |

## 2. 立项目标完成情况简述（≤2000 字，可直接粘贴）

【项目定位】
针对硬件改版中“原理图换件—同步PCB—改走线—重跑DRC”流程高度依赖手工、容易漏改的问题，开发基于嘉立创EDA专业版 CLI/JS API 的改版 Agent（EDA Revision Agent），在原生 .eprj3 工程内完成增量改版并产出可复核证据。

【已完成（截至2026-12-30）】
1. 打通无头闭环：lceda-pro open --headless → 会话内 JS 调用 sch_SourcePrimitiveComponent、sch_PrimitiveWire、pcb_PrimitiveComponent、pcb_PrimitiveLine/Via/Pour、rebuildAllCopperRegions、pcb_Drc 等 API → 保存并重开复验。
2. 真实整板案例 Case 1：6 层 GNSS 追踪板（ESP32-S3 + ML307C 4G + GNSS + IMU + 13P 裸屏）在原生 V69 工程内回填到 V6.15（13P）版。
   - 原理图：35 颗 0603 电阻换为 0402 立创料号；Q1→AO3401A；SW1→卧贴 MSK-12C02；SW2–4→TS-1140SP 并补接线；L2→VLS6045EX-1R5N-H；10 颗测试点→PG-F13653-0103T；新增 BT1/BT2 电池焊盘。
   - PCB：128 件 / 529 焊盘按 V6.15 坐标与朝向摆放；移植 951 段走线、154 个过孔（含 6 颗 GND 缝合孔）、4 块铺铜；重灌铺铜并重开复验，DRC total = 0（间距 0 / 未连接 0 / 网表错误 0，0.1mm 规则）。
   - 网表：83 个网络与 V6.15 基准逐脚一致，0 处意外差异（仅 BT1/BT2 新焊盘及 J5 12/13 假焊盘 3 项有意差异）。
3. 关键技术突破：无头会话中 pcb_PrimitivePad.modify/delete 对器件焊盘不落盘；改为改写项目库封装源（lib_Footprint.openInEditor → getDocumentSource → 修改 PAD 记录的坐标/尺寸/角度/圆角 → updateDocumentSource），对齐 27 个封装并补齐圆角比例，消除封装几何差异造成的成批间距违规；J5 封装按 HYCW106-TF09-170B 落位；为 6 个孤立 GND 焊盘补缝合过孔。
4. 交付物：成品原生 EDA 工程（可直接用嘉立创EDA专业版打开）、器件改动清单、Protel 网表与比对报告、DRC 原始验证结果、过程脚本，均放在公开仓库 cases/case1_gnss_v69_to_v615/ 下。
5. 真实整板案例 Case 2（2026-12-27，后续 R2/R3 迭代至 R3c）：同一原生工程由竖版 36.1×80.3 改为横卧 72.0×36.1（R9 终态：117 件/520 焊盘/1362 线/265 孔/4 铺铜/82 网；TP1~10 已删；R7 缩板：TF 卡槽 J5 卡口朝底边外靠 Type-C、SIM J3 移到 TF 右侧、ESP32 靠 4G、GNSS 靠 ESP32；R8：SW1 拨片开关转 90° 拨柄伸出板边、屏边 7 颗电容全部移出屏框、全板 0 个 90° 拐角全部 45°/135°），并按用户 6 条要求做 T12 布局修正：U1 原地转 180° 使天线端朝外、TP1~7 移出按键下方到同面空旷区、LED1~4 靠右板边（LED4=WS2812B-2020）、U12/U13 移右下安静区（距 L2 由 6.2/9.4 mm→≈52/59 mm）、OUTLINE 84.1→72.0、125/125 位号角度与器件对齐；Freerouting + 自写离线 A* 分三步清掉 14 条间距 + 26 条未连接（13 个未布通网络）；重开复验 DRC total 0，Protel2 网表 82 网 390 脚逐脚 0 差异，并原生导出 Gerber。后续 R2/R3 审计优化（电源主干 209 段原位加宽、去耦贴引脚、L2 移到 U3 正下方、屏幕背面禁布等）均在 DRC 0 + 网表 0 差下完成。证据在 cases/case2_gnss_v69_relayout/ 下。
6. 真实整板案例 Case 3（2026-12-30）：交付零第三方依赖验证 CLI `tools/verify_revision.py`——`netlist-diff` 对原理图/PCB 的 Protel2 网表逐网逐脚比对（输出 JSON/Markdown，一致 exit 0、差异 exit 1）；`drc-report` 归一化 `drc_final.json`/`drc_summary.json`/`final_verify_raw.json` 输出统一 DRC 报告。用 Case 2 真实网表（82 网/390 脚/0 差）、注入缺陷网表（删 J5-2 能准确检出 SD_CS 差 1 脚）、注入 1 条 DRC 违规样本（能返回 exit 1 并列出类别）与 Case 1/2 四份 DRC 证据自测，7 项全过（`cases/case3_verify_cli/run_case.py`）。
7. 真实多 Agent 协同（2026-12-19~30）：项目由 3 个不同宿主/平台的 AI Agent 在同一协作台接力完成（底层模型均为 DeepSeek-V4.1-Flash）——AI-A（WorkBuddy）负责协作规则、Case 1、渲染、验证 CLI 与通用 SKILL.md；AI-B（DeepSeek Harness）负责 KiCad 母版电气体检修复与 EDA 导入；AIC（千问办公）负责 T12 横卧重排、DRC 清零、R2/R3 优化与 Case 2 提交。通过写锁、只追加日志、强制“精华笔记”机制交接；详见 docs/model-compatibility.md（如实注明：这是同一模型跨宿主协同开发记录，不等同于多厂商横向基准）。
8. 通用 Agent Skill：仓库根目录提供 `SKILL.md`（面向任意支持的 Agent，含前置条件、7 步工作流、机器判定的验证门禁、命令示例、安全红线与已知边界），配套 `tools/verify_revision.py`、`tools/run_work.py` 与 Case 1/2/3 可直接跑。

【当前未完成/如实说明】
- 3 个可运行测试案例已全部完成（Case 1 回填换件、Case 2 横卧重排+T12/R2/R3 布局优化、Case 3 网表比对+DRC 报告 CLI）；已提供通用 `SKILL.md`（详见根目录）。
- 演示视频待录制；板子目前完成 EDA 设计与 DRC 验证，尚未打样/上电实测。
- 同任务横向模型实测仅 1 家：DeepSeek DeepSeek-V4.1-Flash（WorkBuddy Agent）；其它厂商未做同任务基准，不虚报。项目历程中实际使用过 DeepSeek 同一厂商 **4 个模型版本**（DeepSeek V4 Pro、DeepSeek V4.1 Flash、DeepSeek V4.1 Flash 1017、DeepSeek Flash 1214），未做同任务受控对比，只作真实使用记录。真实多 Agent 协同已记录（WorkBuddy + DeepSeek Harness + 千问办公，同为 DeepSeek-V4.1-Flash）。

## 3. 演示视频脚本（建议 4–5 分钟，2026-12-30 按 3 个案例更新）

> 发布前先录屏 + 旁白；画面里保留话题字幕。仓库现有 3 个案例：Case 1 回填、Case 2 横卧重排+R2/R3、Case 3 验证 CLI；三个 AI 协同过程可讲 30 秒。

| 时间 | 画面 | 旁白要点 |
|---|---|---|
| 0:00–0:25 | 标题页（项目名 + 话题） | 硬件改版靠手工容易漏改；我们做 EDA Revision Agent，AI 在原生嘉立创EDA工程里完成改版并留可复核证据 |
| 0:25–1:15 | 嘉立创EDA专业版打开 `cases/case1_gnss_v69_to_v615/project/gnss_board_v69.eprj3`；看原理图/BOM 差异 | Case 1：原生 V69 回填 V6.15(13P)；35 颗电阻 0603→0402、Q1/SW/L2/TP 换型、BT1/BT2 电池焊盘；128 件/529 焊盘/951 线/154 孔/4 铺铜 |
| 1:15–2:20 | 打开 `cases/case2_gnss_v69_relayout/project/gnss_board_v69.eprj3`，对比竖版/横版渲染图 `evidence/render_exact_both.png` | Case 2：同一 6 层板横卧重排 36.1×80.3→72.0×36.1；GNSS 左上/4G 右上/SIM 在 TF 右侧/TF 开口朝底边外/SW1 拨柄朝外，R9 终态 117 件/520 焊盘/1362 线/265 孔/82 网、0 个 90°拐角 |
| 2:20–3:10 | 终端跑 Case 3：`python cases/case3_verify_cli/run_case.py` 与 `tools/verify_revision.py netlist-diff ...` | 一键验证：Protel2 网表 82 网/390 脚 0 差；故意删掉 J5-2 能立刻报 SD_CS 差 1 脚；DRC 报告 total 0（Case 1/2 四种 JSON 形态都兼容） |
| 3:10–3:50 | 展示协作台/日志与仓库提交记录 | 异常处理与协同：焊盘不落盘→改项目库封装源；FR 漏线→自写离线 A* 补；3 个 AI（WorkBuddy、DeepSeek Harness、千问办公）用写锁+只追加日志+强制精华笔记接力，每步都有证据 |
| 3:50–4:30 | 仓库页面 + 完成度/不足 + 结束页（话题） | 3/3 可运行案例、DRC 0、网表 0 差；如实说明：尚未打样/上电实测、通用 Skill 封装与视频后续补齐；感谢观看 |

## 4. 视频发布信息模板（话题须原样出现）

**标题：**
`GNSS追踪板EDA改版Agent｜原生嘉立创EDA横卧重排·DRC 0·3个可运行案例 #嘉立创EDA AI生态热身赛`

**简介：**
```
项目仓库：https://github.com/bywindward/eda-revision-agent
演示 EDA Revision Agent 在真实 6 层 GNSS 追踪板上的 3 个案例：
Case 1 原生 V69→V6.15(13P) 回填换件（83 网 0 差、DRC 0）；
Case 2 横卧重排（R10 终态 72×36.1）+ 布局/丝印/传感器/电源/45°倒角优化（82 网 390 脚 0 差、DRC 0）；
Case 3 一键网表逐脚比对 + DRC 报告 CLI（真网表 0 差、注入缺陷可检出）。
全程由 WorkBuddy、DeepSeek Harness、千问办公三个 AI Agent 协作完成。
#嘉立创EDA AI生态热身赛
```

**发布检查清单：**
- [ ] 视频标题或简介中**原样**包含 `#嘉立创EDA AI生态热身赛`
- [ ] GitHub README.md 中**原样**包含 `#嘉立创EDA AI生态热身赛`（已含）
- [ ] 仓库可见性 = Public（提交前检查页面未登录可访问）
- [ ] 视频链接回填表单「项目演示视频」
