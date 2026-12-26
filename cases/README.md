# 测试案例

> 规则要求仓库包含至少 3 个可运行的测试案例。当前 **Case 1、Case 2 已实测完成（2/3）**，Case 3 仍待补齐。

| 编号 | 案例 | 输入 | 预期结果 | 状态 |
|---|---|---|---|---|
| Case 1 | 原生 EDA 工程回填：原理图换器件 + PCB 布局/走线移植 + 网表/DRC 复验 | [`case1_gnss_v69_to_v615`](case1_gnss_v69_to_v615/README.md)（含成品工程、脚本、证据） | 83 网逐脚一致（仅已知有意差异）、DRC total 0 | ✅ 已实测（2026-12-25） |
| Case 2 | 同一板横卧重排（36.1×80.3→72.0×36.1）+ T12 布局/旋转/丝印/传感器修正 + 重布 + 网表/DRC 复验 | [`case2_gnss_v69_relayout`](case2_gnss_v69_relayout/README.md)（含成品工程、脚本、证据） | 网表 80 网逐脚 0 差、DRC total 0、尺寸/角度/位号符合要求 | ✅ 已实测（2026-12-27） |
| Case 3 | （待补）自动化网表比对 + DRC 报告生成 CLI | 待补 | 一条命令输出差异报告与 DRC 结果 | ⬜ 未完成 |

## Case 1 摘要（GNSS 追踪板 V69 → V6.15 13P）

- 真实 6 层 GNSS 追踪板（ESP32-S3-WROOM-1U + ML307C + GNSS + IMU + 13P 裸屏），原生嘉立创EDA工程；
- 结果：128 件 / 529 焊盘 / 951 走线 / 154 过孔 / 4 铺铜 / 83 网；
- 重开工程执行 `pcb_Drc.checkDetailed()`：**total 0**（间距 0 / 未连接 0 / 网表错误 0）；
- 证据：`case1_gnss_v69_to_v615/evidence/`（DRC 摘要、原始返回、Protel 网表、网表比对、器件清单）；
- 可直接打开的成品工程：`cases/case1_gnss_v69_to_v615/project/gnss_board_v69.eprj3`。

## Case 2 摘要（同一块 GNSS 追踪板：横卧重排 + T12 布局改造）

- 改前（V69 原生 DRC0 基线，竖版 36.1×80.3）：128 件 / 529 焊盘 / 951 线 / 154 孔 / 83 网；
- 改后（横版 72.0×36.1）：125 件 / 524 焊盘 / 1638 线 / 254 孔 / 4 铺铜 / 80 网；
- T12：U1 转 180°（天线端朝外）、TP1~7 移出按键下方到 B 面左下、LED1~4 靠右缘（LED4=WS2812B-2020）、U12/U13 移右下安静区（距 L2≈52/59 mm）、OUTLINE 84.1→72.0、125/125 位号角度对齐、render_exact.py 支持位号角度；
- 布线：Freerouting 2.6.0 + 自写离线 A* 补线（清 14 条间距 + 26 条 NC），重开工程 `pcb_Drc.checkDetailed()` **total 0**；Protel2 网表 80 网 392 脚逐脚 0 差异；
- 证据：`case2_gnss_v69_relayout/evidence/`（DRC、网表比对、渲染图、Gerber、edits 明细、原始返回）；
- 可直接打开的成品工程：`cases/case2_gnss_v69_relayout/project/gnss_board_v69.eprj3`。

> 说明：Case 1 / Case 2 的脚本取自本次真实会话（部分含固定路径/依赖前序状态），用于复核，不等同于“一键可运行”的通用 CLI；Case 3 与通用封装仍在开发中。
