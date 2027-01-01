# 测试案例

> 规则要求仓库包含至少 3 个可运行的测试案例。当前 **Case 1、Case 2、Case 3 均已实测完成（3/3）**。

| 编号 | 案例 | 输入 | 预期结果 | 状态 |
|---|---|---|---|---|
| Case 1 | 原生 EDA 工程回填：原理图换器件 + PCB 布局/走线移植 + 网表/DRC 复验 | [`case1_gnss_v69_to_v615`](case1_gnss_v69_to_v615/README.md)（含成品工程、脚本、证据） | 83 网逐脚一致（仅已知有意差异）、DRC total 0 | ✅ 已实测（2026-12-25） |
| Case 2 | 同一板横卧重排（36.1×80.3→72.0×36.1→R10 终态 72.0×36.1）+ 重布 + 网表/DRC 复验 | [`case2_gnss_v69_relayout`](case2_gnss_v69_relayout/README.md)（含成品工程、脚本、证据） | 网表 82 网 390 脚 0 差、DRC total 0、全板 0 直角、尺寸/角度/位号符合要求 | ✅ 已实测（2027-01-01 R10 终态） |
| Case 3 | 一键网表逐脚比对 + DRC 报告 CLI（`tools/verify_revision.py`） | [`case3_verify_cli`](case3_verify_cli/README.md)（含真实网表、注入缺陷输入、自测与期望输出） | 真网表 0 差 exit 0；注入缺陷能检出 exit 1；DRC 报告 total 0 | ✅ 已实测（2026-12-30） |

## Case 1 摘要（GNSS 追踪板 V69 → V6.15 13P）

- 真实 6 层 GNSS 追踪板（ESP32-S3-WROOM-1U + ML307C + GNSS + IMU + 13P 裸屏），原生嘉立创EDA工程；
- 结果：128 件 / 529 焊盘 / 951 走线 / 154 过孔 / 4 铺铜 / 83 网；
- 重开工程执行 `pcb_Drc.checkDetailed()`：**total 0**（间距 0 / 未连接 0 / 网表错误 0）；
- 证据：`case1_gnss_v69_to_v615/evidence/`（DRC 摘要、原始返回、Protel 网表、网表比对、器件清单）；
- 可直接打开的成品工程：`cases/case1_gnss_v69_to_v615/project/gnss_board_v69.eprj3`。

## Case 2 摘要（同一块 GNSS 追踪板：横卧重排 + T12 布局改造）

- 改前（V69 原生 DRC0 基线，竖版 36.1×80.3）：128 件 / 529 焊盘 / 951 线 / 154 孔 / 83 网；
- 改后（横版 R10 终态 72.0×36.1）：117 件 / 520 焊盘 / 1362 线 / 265 孔 / 4 铺铜 / 82 网（390 脚 0 差；TP1~10 已删除）；R7 缩板：TF 卡槽 J5 卡口朝底边外、SIM J3 移到 TF 右侧、ESP32 靠 4G、GNSS 靠 ESP32；R8：SW1 转 90° 拨柄朝板外、屏边 7 颗电容全部移出屏框、全板 90° 拐角倒为 45°；R9：J2 天线座外移(距 GNSS 1.96mm)、U8 左移 1.5mm(距 J4 1.41mm)、TF 下移 0.45mm(距 ESP32 0.98mm)、屏右 U7/C30/R12/R13 移出真实屏框(u≤51.4)、U13 磁力计移到左下角(距 GNSS 13.5mm)、45°八向 A* 重布；R10：LED4/C39 供电 3V3→VSYS，新增 Q7/Q8(2N7002) 电平隔离，4G_BOOT/RESET 接 ESP32 IO40(33)/IO42(35)。
- T12：U1 转 180°（天线端朝外）、TP1~7 移出按键下方到 B 面左下、LED1~4 靠右缘（LED4=WS2812B-2020）、U12/U13 移右下安静区（距 L2≈52/59 mm）、OUTLINE 84.1→72.0、125/125 位号角度对齐、render_exact.py 支持位号角度；
- 布线：Freerouting 2.6.0 + 自写离线 A* 补线（清 14 条间距 + 26 条 NC），重开工程 `pcb_Drc.checkDetailed()` **total 0**；Protel2 网表 82 网 390 脚逐脚 0 差异（R10 终态）；
- 证据：`case2_gnss_v69_relayout/evidence/`（DRC、网表比对、渲染图、Gerber、edits 明细、原始返回）；
- 可直接打开的成品工程：`cases/case2_gnss_v69_relayout/project/gnss_board_v69.eprj3`。

## Case 3 摘要（一键网表比对 + DRC 报告 CLI）

- 工具：`tools/verify_revision.py`（Python 3.9+ 标准库，零第三方依赖，可离线）；
- `netlist-diff`：解析两份 Protel2 网表（原理图 vs PCB），逐网逐脚比对并输出 JSON/Markdown；退出码 0=一致、1=有差异；
- `drc-report`：兼容 `drc_final.json` / `drc_summary.json` / `final_verify_raw.json`（`{ok,value:"<json>"}`）多种形态，输出统一 DRC 报告；
- 实测：Case 2 真网表 82 网 / 390 脚 / 0 差（exit 0）；注入缺陷（删掉 SD_CS 的 J5-2）准确检出（exit 1）；Case 1/2 四份 DRC 证据全部 total 0；`python cases/case3_verify_cli/run_case.py` 6 项全过；
- 边界：不做“改名但拓扑等价”的识别、不做有意差异白名单；导出网表本身仍需 EDA CLI（`t12_netlist_dump.js`）。

> 说明：Case 1 / Case 2 的脚本取自本次真实会话（部分含固定路径/依赖前序状态），用于复核，不等同于“一键可运行”的通用 CLI；Case 3 的 `verify_revision.py` 为通用零依赖 CLI。
