# Case 2 · GNSS 追踪板：原生 V69 工程横卧重排 + 布局/丝印/传感器修正（T12）并 DRC 清零

> 实测日期：2026-12-27
> 环境：嘉立创EDA专业版 4.1.128（`lceda-pro` CLI，headless 会话）+ 无头 JS API + 离线脚本（Python 计算几何 / 自写 A* / Freerouting 2.6.0）
> 结果：**DRC total 0**（间距 0 / 未连接 0），重新打开工程复验一致；Protel2 网表 80 网逐脚 0 差异。

## 1. 场景

接 Case 1 的同一块 6 层 GNSS 追踪板（ESP32-S3-WROOM-1U + ML307C 4G + E108 GNSS + LSM6DSV16X + MMC5983MA + 13P 裸屏）。
用户要求把**竖版**（36.1×80.3 mm）的券合规原生工程改成**横卧握持**版（长边水平，屏幕面=B 面朝上），并提出 6 条布局修正（T12）：

1. 测试点 TP1~TP7 不要放在按键正下方，移到同面空旷处（优先 B 面）；
2. LED1~LED4 放到板子边缘、仍与屏同面（LED4 = WS2812B-2020 智能 RGB）；
3. 板长尽量缩：实际 OUTLINE 84.10 mm，先收回铺铜区 72.0 mm，再评估更短；
4. 位号丝印方向对齐（原 39/125 个位号 ATTR 角度与器件角度不一致）；
5. ESP32 U1 旋转反了 → angle 90→270，让无引脚的天线端朝板外（v=0）；
6. 磁力计 U13 / 加速度计 U12 离 L2 功率电感、4G 模组太近（6.2 / 9.4 mm），移到安静区（目标 ≥20 mm），C37 10µF 紧随。

## 2. 输入与输出

| 项 | 改前（V69 原生 DRC0 基线） | 改后（本案例终态） |
|---|---|---|
| 尺寸（OUTLINE） | 36.1 × 80.3 mm（竖版） | **72.0 × 36.1 mm**（横版；OUTLINE 为多段线，旧的 84.1 mm 残留线已清） |
| 器件 / 焊盘 | 128 件 / 529 焊盘 | **125 件 / 524 焊盘** |
| 走线 / 过孔 / 铺铜 | 951 段 / 154 孔 / 4 块 | **1638 段 / 254 孔 / 4 块** |
| 网络 | 83 网 | **80 网**（Protel2 原理图↔PCB 逐脚 392 脚 0 差异） |
| DRC（重开复验） | total 0 | **total 0**（间距 0 / 未连接 0，规则「自定义配置1」0.1 mm） |

> 中途态（横卧重排完成、T12 之前）：125 件/524 焊盘/≈1203 线/233 孔/80 网，但 OUTLINE 实测 84.10×36.10 mm、DRC 3、39/125 位号角度不一致、U1 朝内、TP 在按键下、U12/U13 贴近 L2 —— 即本次 T12 要解决的全部问题。

- 输出工程：[`project/gnss_board_v69.eprj3`](project/gnss_board_v69.eprj3)（约 9 MB，可直接用嘉立创EDA专业版打开）
- 证据：[`evidence/drc_final.json`](evidence/drc_final.json)、[`evidence/netlist_compare.json`](evidence/netlist_compare.json)、[`evidence/render_exact_bottom.png`](evidence/render_exact_bottom.png)、[`evidence/t12_final_gerber.zip`](evidence/t12_final_gerber.zip) 等

## 3. 做了什么

### 3.1 原理换件（横卧重排阶段，80 网逐脚核对通过）

删 LED4(旧)/Q8/R49/R50/R42，新增 **LED4 = WS2812B-2020-V6**（C52917434）、**J5 = SH-TF-01A**（C22383473，TF 座右缘插口朝内）、**L2 = XFL4020-222MEB**（C5361188）、**C39 100nF**；J7→J5 改名并补 J5 引线。LED4 为 WS2812B-2020 单线 RGB（3=LED4_K 数据、4=3V3、2=GND、1=DO）。

### 3.2 T12 布局改造（`scripts/t12_gen_apply.py` → `t12_apply.js` → `t12_clean.js`）

| 项 | 改动 |
|---|---|
| 板框 | OUTLINE 层改为多段线矩形 `["R",500,0,1421.26,2834.65]`＝72.0×36.10 mm；删除旧 84.1×36.1 的 4 条残线（EDA Line API 删不掉，关工程后按 epcb2 文本删除，备份见 `_lab/eda/BAK_..._before_outline_edit.epcb2`） |
| U1 ESP32 | 原地转 180°：EDA angle 90 → **270**，无引脚天线端朝 v=0 板外 |
| TP1~TP7 | B 面左下空旷区一行：(4.6/6.6/8.6/10.6/12.6/14.6/16.6, 30.6)，不在任何按键下方、全部同面 |
| LED1~3 | B 面右缘竖排 (70.6, 16.2 / 19.1 / 22.0) |
| LED4 + C39 | LED4 (70.2, 25.0)，C39 (67.1, 25.55) 紧随 |
| U12 / U13 | B 面右下：U12 (57.0, 29.0)、U13 (64.0, 29.0)；C37 (59.9,27.6)、C35/C36 (59.9, 29.0/30.4) 紧随。距 L2 ≈52/59 mm、距 U8 ≈49/55 mm（原 6.2/9.4 mm） |
| J3 SIM | (16.0, 30.0) → (16.0, 28.8)：原来 J3 的 2 脚焊盘伸出板外 0.93 mm（旧重排遗留 DRC 未报，但违反"板外禁焊盘"） |
| 位号丝印 | 125/125 位号 ATTR.angle 与器件 EDA angle 对齐（36 个 180° 翻转 + 10 个位置微调防压焊盘/出界） |
| 渲染脚本 | `render_exact.py` 同步升级：板框从 POLY 读、位号按 ATTR.angle 旋转绘制 |

### 3.3 布线（Freerouting + 离线 A* 补线，`scripts/t12_router.py` / `t12_step1~3.py`）

1. 旧线全清后导出 DSN（修补：删导出 keepout、via0 circle 12→24、加真实定位孔 keepout、声明 `(plane GND Inner1)/(plane 3V3 Inner4)`、空 `(wiring)`）→ Freerouting 2.6.0（Java 25，`-mp 12 -mt 2 --router.optimizer.enabled=false`，12 轮）→ 导入 SES（内嵌文本 `new File`）→ 过孔 0.6/0.3 → 4 铺铜重灌。
2. 导入后 DRC 40 = **14 条间距 + 26 条 NC（13 网未布通）**。用离线 A*（6 层 0.25 mm 栅格，CLEAR=0.13，障碍=焊盘/走线/过孔/定位孔，另把 U3.15 EP 多边形 bbox 当障碍）分三步清零（每步应用→重灌→重开 DRC）：
   - **Step1 清 14 条间距**：KEY2 竖段左移进 J1.13 焊盘(铜右缘 32.18)与定位孔(边缘 32.67)之间的 0.49 mm 夹缝（u=32.42，两侧间隙各 0.113 mm）；GND 两处桩线改走 J1.13/14(通孔)→A1B12 斜线；4G_BOOT 过孔 (13.90,9.56)→(13.70,9.70) 离 U3 EP；SW_L1 删掉穿过 U3 EP 的 2 段后 A* 从 U3.8 连回 L2.1；USB_MOD_VBUS / LCD_MOSI / SD_CS / CC2 全 A* 绕 SW1 双孔 / J5 孔。→ DRC 26（仅 NC）
   - **Step2 补 12 个 NC 网**：3V3（LED4.4→C39.1→U13.2；另删 R16.1 上方绕的 V 形 3V3 两段、给 R16.2→C12.1 重新接法，让 LED2_A 的 R16.1 焊盘不再被封死）、VCC_RF、GNSS_ANT×2（12 mil 线宽）、GNSS_1PPS×2、SD_MISO、LED4_K、LED1~3 的 A/K 六条长线（约 45~49 mm 跨板）。
   - **Step3 收尾**：删 step2 接错面的一条直线（C12.1 是 F 面焊盘）；A* 把 3V3 的 R16.2、R17.2 分别接回过孔 26aca9；补 GND 过孔 (70.65,25.75)（新 3V3 走线把 LED4.2/C39.2 靠 B 面 GND 铺铜的连接切断了，加过孔落到主地平面后恢复；在复制工程上先做过验证）。
   - **结果：DRC total 0；重开新会话复验仍 0。**

### 3.4 关键坑（都是这次真踩到的）

- **板外焊盘**：J3 2 脚伸出板外 0.93 mm（旧 DRC 不报）→ 挪 J3 v 30→28.8。
- **EDA Line API 删不掉 OUTLINE 层的旧线**：只能关工程后改 epcb2 文本（改前先备份 + 重新打开验证）。
- **POLYGON 焊盘 DRC 按 bbox 判**：U3.15 EP 是梳齿多边形，但 DRC 间距把它当整个 bbox(13.21..14.79, 4.80..9.20) → 4G_BOOT 过孔/走线会撞；离线布线和修线必须用 bbox 当障碍。
- **通孔焊盘跨层**：J1 只有 13~16 是槽孔通孔（OVAL 1.0×2.1 mm，SLOT 0.6×1.8/1.2 mm），其余是 F 面贴片；离线障碍模型必须只把 13~16 当通孔，否则会把 KEY2 可走区算错。定位孔（NPTH 0.7 mm，FILL 圆）r=0.35；SW1 两孔 r=0.45；J5 两孔 r=0.5。
- **A* 的"口袋"陷阱**：R16.1 焊盘被 3V3 走线(22.39,22)→(23.44,20.95)→(24.49,22) 围死在 1 mm² 口袋 → LED2_A 无路可走；删 V 后还要保证 R16.2 / R17.2 岛仍有平面连接（接回过孔 26aca9）。
- **平面铺铜被新走线切断**：新 B 面走线把 LED4.2/C39.2 靠 B 面 GND 铺铜的连接切断 → 补 GND 过孔落主平面；判断"某过孔是否落在主铺铜岛"可以先栅格化 POURED 多边形做连通域（见 `AI协作台/08` §11.2）。
- **焊盘面别搞错**：C12.1 是 F 面焊盘，B 面画线到同坐标不连通（step2 踩过，step3 改正）。

## 4. 可复核结果

```json
// evidence/drc_final.json
{
  "rule": "自定义配置1",
  "components": 125, "pads": 524, "tracks": 1638, "vias": 254, "pours": 4,
  "drc_total": 0, "drc_by": {}
}
```

- 网表：`evidence/netlist_compare.json` → `pcb_nets=80, sch_nets=80, pcb_comps=125, sch_comps=125, total_pins_pcb=392, total_pins_sch=392, same=true, net_pin_diffs=0`。
- 渲染：`evidence/render_exact_bottom.png`（B 面：屏 U11、三键、右缘 LED1-4、左下 TP1-7、右下 U12/U13/C37）、`evidence/render_exact_top.png`（F 面：4G 左 / ESP32 中 / GNSS 右）。
- Gerber：`evidence/t12_final_gerber.zip`（EDA `pcb_ManufactureData.getGerberFile()` 导出：6 层铜 + 丝印/阻焊/钢网/板框 + PTH/NPTH/过孔钻孔 + FlyingProbe）。
- 编辑明细：`evidence/edits/t12_edits_step1~3.json`（每步删/加线、加孔清单，坐标为横卧 u,v/mm）。

## 5. 复现方式

```powershell
# 重跑最终校验（不改工程；先改 tools/run_work.py 顶部 EXE 路径）
python tools/run_work.py cases/case2_gnss_v69_relayout/project `
  cases/case2_gnss_v69_relayout/scripts/work_final_verify.js out_verify.json
# 预期：drc.total = 0，comps=125, pads=524, lines=1638, vias=254, pours=4
```

| scripts 文件 | 作用 |
|---|---|
| `relayout_place.py` | 横卧 125 件坐标表 PLACE 与越界/重叠检查 |
| `t12_gen_apply.py` + `t12_apply.js` + `t12_clean.js` | T12 布局：旋转/移动 20 件、板框改多段线、清理 LCEDA 随移动拖出的残线 |
| `t12_place_check.py` | T12 新坐标离线碰撞检查 |
| `t12_patch_dsn.py` | DSN 修补（keepout/plane/via0/空 wiring） |
| `gen_import_ses_t12.py` + `work_import_ses_t12.js` | 清线/孔/铺铜 → 内嵌 SES 导入 → 过孔改 0.6/0.3 → 建 4 铺铜重灌 |
| `t12_router.py` + `t12_step1.py` / `t12_step2.py` / `t12_step3.py` | 离线 A* 补线 / 间距修复（含 THT 焊盘、EP bbox、定位孔等障碍模型） |
| `t12_gen_edits_js.py` | 把 edits json 生成"删/加线/加孔→重灌→保存→DRC"的无头 JS |
| `t12_diag.js` / `work_final_verify.js` | 只读 DRC 明细 / 最终重开复验 |
| `t12_netlist_dump.js` + `t12_netlist_cmp.py` | 导出 Protel2 网表并逐网逐脚比对 |
| `t12_export_gerber_final.js` | 无头导出 Gerber |
| `render_exact.py` | 只读解析 `pcb1.epcb2` 的精确渲染（含真实 POURED、位号角度） |
| `work_apply_final_edits.js` / `planner.py` / `astar_eda.py` / `make_final_v3.py` / `build_final_edits.py` / `route_all_nc.py` | 横卧重排前期批量补线用的旧 A* 工具链（保留作参照） |

> 说明：脚本是本次真实会话脚本，部分含固定路径/依赖前序状态（如 `t12_step1.py` 读 `t12_copper_import.json` 这类由 `work_dump_copper.js` 导出的中间态），用于复核过程，不等同于"一键 CLI"。

## 6. 下单/装配注意

- LED4 买 **WS2812B-2020-V6**（C52917434，2020 4 脚）；L2 买 **XFL4020-222MEB**（C5361188，2.2µH ≥2A；PCB 封装名显示 XAL4030-332MEC，**下单前核对实物尺寸/料号**）；J5 买 **SH-TF-01A**（C22383473）。
- 本板只完成 EDA 内设计与 DRC 验证，**尚未打样/上电实测**。
- 固件约束不变：LED4_K(IO41) 与 4G_PWRKEY(IO6) 仅开漏；IO35~37 悬空；TF/屏共用 SCLK/MOSI 各自 CS。

## 7. 已知限制

- 走线为 Freerouting + 网格 A* 产出，A* 补线多为 0.25 mm 阶梯折线（DRC/电气合规，观感一般）；后续可做折线平滑。
- 位号仅做角度对齐与防重叠微调，丝印未做全面美化。
- 工作流程强依赖本机 `lceda-pro` 4.1.128 无头 JS API 与离线 Python 工具链；更高版本需重新验证。

## 8. 更新（2026-12-27 03:00）· 设计审查后第一轮优化：电源走线原位加宽

设计审查（对照手册/规范）后按优先级做的第一轮优化（**未加 ESD，按用户要求本板不做 ESD**）：

- 电源网络（VSYS / BAT+ / 3V3 / VUSB / VBUS）共 264 段 10 mil 走线中，**209 段原位加宽**（保持端点与层不变，逐段 check_seg + 定位孔间距校核取最大可用宽度：32/28/24/20/16/12 mil；3V3 30 段、VSYS 31 段、BAT+ 12 段、VUSB 9 段、VBUS 6 段可到 32 mil；其余受邻居限制保持原宽）。
  位置紧邻冲突的 1 对（3V3 竖段 vs VSYS 斜段，中心距 0.45 mm）回调为 12/14 mil，最终 **DRC total 0**（重开无头新会话复验 0）。
- 终态：125 件 / 524 焊盘 / **1642 线** / 254 孔 / 4 铺铜 / 80 网；DRC total 0；Gerber 已重新导出（`evidence/t12_final_gerber.zip`）。
- 证据：`evidence/edits/t12_edits_opt1.json`、`t12_edits_opt2.json`、`scripts/opt1_widen.py`、`evidence/drc_final.json`、`evidence/final_verify_raw.json`。

**尚未做（审查清单里剩余项，下一轮）**：① 功率电感 L2 移到 U3 旁（现 11–13 mm）；② 把 C23/C9/C10/C11 挪到 U1 pin2 旁（现 14–20 mm）；③ C19/C20/C21 挪到 ML307C VBAT 脚旁（现 47–52 mm）；④ U12/U13 移出 TF 卡座背面投影区并把下方 3V3/LCD/SD 线挪开；⑤ ML307C RESET/BOOT 上拉电平核对（VSYS→可能应 VCCA_1V8）；⑥ GPIO3 下拉、LED 限流/背光电阻调整、LED4 供电（3V3 低于 WS2812B 常见下限）、D1→SS34 选型、U9 VCCA 本地去耦。

## 9. 2026-12-27 第二轮优化（审计后 R2，DRC 0，commit 待推）

在 03:00 第一轮（电源原位加宽 209 段）之后，按“元器件逐一核对（手册/规范）+ 摆放优化”的审计结论做的第二批改动（ESD 按要求不加）：

| 项 | 之前 | 之后 | 证据 |
|---|---|---|---|
| C23/C10/C9/C11（U1 3V3 去耦） | 距 U1.pin2 14.2–19.7mm | **C23(22.6,3.5)、C10(23.0,4.4)、C9(27.9,6.0)、C11(29.2,6.0)** → 距 pin2 0.8–4.6mm；3V3 短走线 + GND 补孔 | `evidence/edits/optR2_edits_a.json` |
| C19/C20/C21（ML307C VBAT 高频旁路） | 在 47–52mm 外（等于没接） | **C19(3.15,17.5)、C20(3.9,10.75)、C21(1.65,10.5)** → 距 U8.42/43 2.3–3.4mm，各自 A* 接回 U8.42/43（B 层） | `optR2_edits_b.json` |
| L2 功率电感 | 距 U3 SW 脚 10.9–12.9mm，SW_L1 53.5mm/10mil | **L2→(13.6,2.8) 位于 U3 正下方**（两焊盘在 U3.6-9 下方 2.4mm 处）；SW_L1/SW_L2 重布：SW_L1 段 16–20mil、SW_L2 段 20mil（避开 U3.15 EP bbox 与 GNSS_TXD 过孔，间 0.375/0.395mm） | `optR2_edits_c/d.json` |
| U12 LSM6DSV16X（IMU） | 在 TF 卡座背面 (57,29) | **→ (6.0,25.7) B 面左下空旷区**（不在任何器件背面；下方仅 1 条 EN 内层线；距 L2 新位 24mm）；C35(4.15,24.3)/C36(6.0,23.55) 随迁；3V3 扇出孔、GND 走铺铜 | `optR2_edits_e.json` |
| U13 MMC5983MA（磁力计） | 在 TF 卡座背面 (64,29)，正下方 3V3/LCD_MOSI/SD_CS 多条 | **→ (61.8,13.5) B 面 GNSS 模块背面安静区**（正下方仅自身的 IMU_SCL 斜线与 GNSS_1PPS F 层线；距 VSYS 干 2.1mm、距 L2 47mm、距 4G 48mm）；C37(58.85,13.75,10µF)、C38(62.6,15.5,100nF) 随迁 | `optR2_edits_e.json` |
| U12/U13 旧区清理 | 旧位置全部铜 + 原 I2C 走线 | 删旧铜 88 line + 18 via；IMU_SCL/IMU_SDA/IMU_CAP 全部重布（SCL 复刻原 via(28.6,18.8) 方案；SDA 经 R51.2↔U13.16↔U1.12↔U12.14；U1.17/U12.13 用短桩 escape）；J5.4(TF VDD)/C39.1 3V3 补孔接回 3V3 面 | `optR2_edits_e.json/e2/e3/e4.json` |

终态：**125 件 / 524 焊盘 / 1700 线 / 261 孔 / 4 铺铜 / 80 网**；新会话 `work_final_verify.js` **DRC total 0**；Protel2 网表 80 网 392 脚 **0 差异**；Gerber 重导（373 KB）；渲染重出（`evidence/render_exact_*.png`）。
审计中仍未做的项目（需改原理图/BOM 或加件，未动）：ML307C RESET/BOOT 上拉域核对（需官方硬件手册）、GPIO3 下拉、LED 限流/背光电阻值、LED4 供电改 VSYS、D1→SS34、U9 VCCA 本地 100nF、ESD（用户明确暂不要）。

## 10. 2026-12-27 第三轮 R3（第一批，部分完成；DRC 0 / 网表 0 差）

起点：R2 终态（1700 线/261 孔，DRC 0）。本轮在 15:05 领锁、备份 `BAK_WORK_RELAYOUT_20261227_R3start.epcb2` 后做了 3 项、全部经新会话复验：

| 项 | 修改 | 结果 |
|---|---|---|
| ① L2 与 U3 courtyard 间隙 0.20→0.60mm | L2 (13.6,2.8)→**(13.6,2.4)**；SW_L2 段改为 (12.42,2.4)-(12.4,5.5) 20mil；SW_L1 段改为 (14.79,2.4)-(14.9,4.5) 16mil；L2 位号移到板内 (15.9,1.35) | 新线间隙 0.144/0.473；SW_L1/SW_L2 各 1 个连通分量 |
| ② U13 旁电容间距 | C37 (58.85,13.75)→**(58.40,13.75)**（C37.1 到 U13.10 间隙 0.235→~0.68）；C38 (62.6,15.5)→**(62.6,16.0)**（U13 本体间隙 ~0.25→~0.75）；IMU_CAP 线 (60.53,13.75)-(59.17,13.75)；3V3 线 (63.08,16.0)-(63.15,16.25) 接回原过孔 | 新线间隙 0.223 / 0.450+ |
| ③ TP 位号丝印 | TP1~TP7 位号下移 0.6mm（v 31.45→32.05，不再贴焊盘）；TP10 位号从板外 (72.38,34.9) 移到板内 (68.75,32.1) | 渲染核对：TP1~7 位号与焊盘分离、互不重叠 |

终态：125 件/524 焊盘/**1700 线/261 孔**/4 铺铜/80 网；`work_final_verify.js` 新会话 **DRC total 0**；Protel2 网表 80 网 392 脚 **0 差**；Gerber 重导（373 KB）；渲染重出。

**本次未做（明确留待下一批，均需较大改动/或与他人确认）**：屏幕背面禁布（C9/C10/C11/C25 在 U11 屏框内、C30/Q3/R27/R28/R32 贴边）、J5 TF 座转向 180°+SD 线重布+TP10 挪位、U4 电池座挪位、F1 挪到 J1 旁（需与 U4/J5 统筹，候选位互斥）、全板直角走线 45° 整理、4G_BOOT/RESET 接 ESP32（IO3/IO40）做烧录桥（需改原理图网表+核对 1.8V 域）。
SW1 朝向结论（本轮早先）：rot 270（拨柄朝板内，与 EDA/3D 一致）不能直接翻 180°（定位柱孔 Slot Region 跨板边 DRC 报错），已回滚保持原样。

## 11. 2026-12-27 R3b：屏幕背面禁布——四颗去耦电容迁出屏框（DRC 0 / 网表 0 差）

- 问题：U11 屏（B 面）丝印框 u20.6–48.6, v3.25–16.75 内压着 C9/C10/C11/C25（R2 挪近 U1.pin2 时放进去了）。
- 方案：把 4 颗电容迁到屏框上方条带（B 面，v=2.62，rot 270，中心 C9 (27.35,2.62)、C10 (30.15,2.62)、C11 (32.95,2.62)、C25 (35.75,2.62)）。原条带被 LED2_A 水平段（v=3.75）挡住没有扇出孔位，于是把 **LED2_A 水平段改道到 v=4.15 绕 via(38.30,4.46)**（6 段：26.15,5→4.15 → 37.80,4.15 → 37.80,3.70 → 38.40,3.70 → 38.65,3.95 → 38.65,4.0 接回原线）。
- 3V3 扇出：每颗电容 3V3 焊盘（v=2.62）竖引 0.93mm 到 via(v=3.55) 落 3V3 层（layer18）；GND 焊盘靠 GND 铺铜直连（新会话 0 NC 验证）。
- 清理：删旧 3V3 簇 23 线 4 孔（含 9 段 layer17 内层线）+ C10 GND 桩/孔 + C25 两段；U1.2/C23 保留原 F 层 3V3 扇出（via 98b154）。
- 验证：新会话 `work_final_verify.js` **DRC total 0**；**1684 线 / 261 孔 / 524 焊盘 / 125 件 / 4 铺铜**；Protel2 网表 80 网 392 脚 **0 差**；Gerber 重导 373KB；渲染重出。
- 备份：`BAK_WORK_RELAYOUT_20261227_R3b_start.epcb2`（改前=R3a）、`BAK_WORK_RELAYOUT_20261227_R3b_caps_ok.epcb2`（成功态）。
- 踩坑：`t12_router.check_via(net,u,v,d_mil=23.622,clear=0.10)` 的第 4 个位置参数是 d_mil 不是 clear，要写 `clear=0.1001`。第一次按错误校验落位，EDA 报 5 条间距错（LED2_A×3、U1.1×2）→ 已回滚重做。
- 仍未做：C30/Q3/R27/R28/R32 离屏边 0.30–1.05mm 的微调；J5 转向 180°+SD 重布+TP10；U4 电池座；F1 近 J1；直角走线 45° 整理；4G_BOOT/RESET→ESP32 IO3/IO40 烧录桥（改原理图+核 1.8V 域）。

## 12. 2026-12-27 R3c：屏边 5 件微调（C30 / Q3 / R27 / R28 / R32）——DRC 0 / 网表 0 差

- C30 (48.9,11.6)→**(49.3,11.6)**：避让屏右边（焊盘左缘 48.45→48.85，离屏框 48.6 出界）；VUSB 32mil 改 50.47→49.30；GND 两段改 (49.30,12.37)-(48.10,12.37)/(49.30,12.37)-(49.99,13.46)。
- Q3 (39.6,18.0)→**(39.6,18.55)**、R27 (42.0,17.8)→**(42.0,18.35)**、R28 (44.1,17.8)→**(44.1,18.35)**、R32 (46.2,17.8)→**(46.2,18.35)**：整体下移 0.55，离开屏底边 16.75。
- 配套改线 11 段：LCD_BL_EN 垂直两段 (38.64,19.50→18.34 经 19.10 与水平相接) + 水平 (38.64,19.10)-(47.05,19.10) + 斜入 R32.1 (47.05,19.10)-(46.71,18.35)；LCD_BK (42.51,16.88)-(42.51,18.35)；LCD_CS (43.59,15.49)-(43.59,18.35)；GND (38.30,16.71)-(38.64,17.60) 与 (45.69,17.16)-(45.69,18.35)。R28.1(3V3) 下移后直接坐在原 via 22d272(44.61,18.43) 上（同网，免线）；R28 原 3V3 线 ff4624 已删。
- 验证：新会话 diag total 0 passed；`work_final_verify.js` **DRC total 0**；125/524/**1684 线/261 孔**/4 铺铜；网表 80 网 392 脚 **0 差**；Gerber 重导；渲染重出。
- 备份：`BAK_WORK_RELAYOUT_20261227_R3c_start.epcb2`（改前=R3b）/ `..._R3c_ok.epcb2`（成功态）。
- 仍待做：J5 转向 180°+SD 重布+TP10；U4 电池座；F1 近 J1；45° 直角整理；4G_BOOT/RESET→ESP32 IO3/IO40 烧录桥（改 sch+核 1.8V 域）。

---

## 13. 2026-12-30 嘉立创EDA 3D 预览实拍（无头光栅渲染，只读导出）

> 用 LCEDA Pro 4.1.128 原生 3D 预览（`dmt_EditorControl.openPcb3DPreview` + `pcb_3DPreview.setCamera` + `getCurrentRenderedAreaImage`，webgpu 引擎 41,116 场景图元）在**临时工程副本**上无头导出，未改动 `WORK_RELAYOUT`/工程；原图 2160×1780，仅裁黑边。

| 正面 F（模组面：4G 左 / ESP32 中 / GNSS 右） | 背面 B（屏幕面：13P 屏座 / 三键 / USB-C / TP） |
|---|---|
| ![3D front](evidence/pcb_3d_front.png) | ![3D back](evidence/pcb_3d_back.png) |

- 原图文件：[`evidence/pcb_3d_front.png`](evidence/pcb_3d_front.png)（2044×949）、[`evidence/pcb_3d_back.png`](evidence/pcb_3d_back.png)（1727×806）
- 采集脚本：[`scripts/capture_3d.js`](scripts/capture_3d.js)（只读；运行方法 `python tools/run_work.py <工程副本> cases/case2_gnss_v69_relayout/scripts/capture_3d.js out.json`，解码 `value` 里的 `front/back.b64` 即得 PNG；换板需改文件顶部相机中心 `C`）
- 说明：3D 预览只影响展示，不参与 DRC；DRC 0 / 网表 0 差仍以 `evidence/drc_final.json`、`evidence/netlist_compare.json` 为准。

---

## 14. 2026-12-31 · R4 整版重排终态（74.0×36.1，DRC 0，网表 0 差）

用户对 R3c 布局提出整版重排要求（GNSS 左上、4G 右上、SIM 座放 4G 旁、J1/J6/U4/F1 贴底边、电源簇 B 面左中重排、传感器 B 面左上安静区），R4 在 `WORK_R4` 隔离副本中完成并整体替换 R3c 为新的打样版：

| 项目 | R3c（旧） | **R4 终态** |
|---|---|---|
| 尺寸 OUTLINE | 72.0 × 36.1 mm | **74.0 × 36.1 mm**（+2 mm，为 U1 与 U8 间放 SIM 座让位） |
| 器件 / 焊盘 | 125 / 524 | **125 / 524** |
| 走线 / 过孔 / 铺铜 | 1684 / 261 / 4 | **1587 / 245 / 4** |
| 网络 | 80 网 392 脚 | **80 网 392 脚，Protel2 逐脚 0 差** |
| DRC（重开复验） | total 0 | **total 0**（间距 0 / 未连接 0 / 其它 0） |
| 位号丝印角度 | 125/125 对齐 | **125/125 对齐**（`r4_align_designators.js`） |

**主要改动**：GNSS U5→左上 (10.45, 9.5) rot270、J2 左上角、C13/C14/L1 贴左侧；4G U8→右上 (62.5, 9.7) rot270（天线脚 U8.35 落 (69.75, 3.1)，J4 右上缘、C24/R45/R46 右侧）；SIM J3→(48.5, 10.9) rot90 夹在 U1 与 U8 之间；J1 贴底边 (36, 31.35)、J6 底边左 (17.5, 34.8)、U4 (43.5, 32)、F1 (42.3, 32.2)；电源簇 B 面左中重排（U3/L2/C19-21/C1/C5/C34/R7/C2/C33/C29/R6/C4/R5）；U13/C37/C38 与 U12/C35/C36 移 B 面左上安静区；R19/R20/C17/R51/R52 顶条、R10/C8 走廊、R11/R33/C22/R26 就近。**U7 因旧位 (52,8) 与新 J3 定位孔 (52.84,6.74) 冲突，移至 (51, 8.75)**。

**过程与关键坑**：
1. 清空旧铜后用 Freerouting 2.6.0 全板重布（`r4.dsn` 74 mm 边界 + 8 个新定位孔，4 轮 → `r4.ses`，57 未布/0 违规）；
2. 自写栅格 A*（`r4_router.py`，0.25 mm/6 层，支持线宽、多边形焊盘 bbox、J1 4 个槽孔矩形）批量补 29 条 NC 网络（660+59 条线、70+4 孔）；
3. **遇到并修掉的真实缺陷**：J3 定位孔与 U7.4 焊盘重叠（旧摆位校验只查焊盘不查槽孔）→ 移 U7 并重布其 5 条网；U3.15 多边形散热焊盘被 FR 短距擦边 → 加 bbox 障碍重布 VSYS/SW_L2；PWR_EN 穿 SW1 槽、SIM_CLK/VUSB 穿 J3 孔、GND 走 J1 槽边 → 删除重布；重复/相邻过孔（VUSB/CHRG/3V3/USB_DP）合并；层 18 走线切 3V3 平面导致 2 个孤岛 → R11.1→R52.1、U11.12→C25.1 重连；
4. 最终重开复验：**DRC total 0**（`evidence/drc_final.json`）、Protel2 网表 0 差（`evidence/netlist_compare.json`）、125/125 位号角度对齐；`evidence/render_exact_*.png` 与 `evidence/pcb_3d_{front,back}.png` 已按 R4 重出。

**已知遗留（非 DRC 项）**：LED4/C39 供电仍为 3V3（WS2812B-2020 标称 3.5–5.5 V，3.3 V 可用但偏暗，建议后续改 VSYS）；4G_BOOT/RESET 未引到 ESP32 烧录桥；ML307C RESET/BOOT 上拉域、GPIO3 下拉、LED 限流/背光电阻、D1→SS34、U9 VCCA 100nF 等待后续原理图/BOM 确认；未打样/未上电实测。


### 14.1 后续修正（2026-12-31 深夜，用户指出 SIM 插卡与 GNSS 备电位置问题）

- **U4（MS621FE GNSS 备份电池座）**：由底边 (43.5, 32.0) 移到 GNSS 模块正下方 **(10.5, 22.5)**；VBCKP 走线从绕板 18-内层长线改为 U4.1→R9.2 直连（13 段 F 层），GND 直接连 U5.13（GNSS 底部 GND 大焊盘，2 段直线），删除旧 21 段/3 孔支路。
- **R11（IO0 上拉）**：由 (43.6, 19.5) 移到旧 U4 位置 **(45.5, 31.5)**，让出 SIM 卡插入通道；3V3→R31.1、IO0→U1.27 重布；清掉 3V3 断头线并把 R28.1/45.84 簇接回 R11.1。
- **原因**：J3 SIM 座开口朝板内下方，插卡时卡体需要占用 u≈44–53、v≈17–30 的通道；原 U4 正好堵在 v29.7–34.3，R11 贴卡边，导致 SIM 卡插不进去；同时 U4 作为 GNSS 备电应靠近 GNSS 缩短 VBCKP。
- 终态复验：**125 件 / 524 焊盘 / 1587 线 / 245 孔 / 4 铺铜，DRC total 0**（新会话 `verify_R4_final3.json`），Protel2 网表 80 网 392 脚 0 差（netlist 未变），125/125 位号角度对齐；U4/U8 位号丝印挪开避免压件；渲染与 3D 图已重出。

---

## 15. 2027-01-01 · R6：TF 卡槽 J5 原地转 270°（卡口朝底边板外）+ R33 挪右缘（DRC 0 / 网表 0 差）

**用户反馈**：R4.1 中 TF 卡槽（J5）插卡口朝向板内（-u 左侧），卡插不进去；要求「把 TF 卡槽换个方向、对着板子外面」，不要求紧贴 Type-C。

**改动**（`scripts/r6_move_j5_r33.js` → `scripts/r6_fix.py` → `scripts/r6_apply.js` → `scripts/r6_labels.js`）：
1. **J5 原地旋转 180°**：中心由 (60.2, 26.9) rot180 改为 **(60.8, 26.5) rot270** —— 焊盘列（1–9 脚）由右侧竖列变为顶部横排（v=21.2），定位孔由 (65.9,23.85)/(65.9,31.85) 变为 **(55.85,32.2)/(63.85,32.2)**；连接器本体/卡口朝下，**卡口与板底边（v=36.1）齐平**，Type-C 同侧朝外，插卡方向为从板底边向板内推入。
2. **R33（SD_CS 下拉）**：由 (67.4, 28.6)（原在插卡通道内）移到右缘 **(72.0, 28.0) rot90**，避开卡体/连接器本体；GND 端就近打孔 (71.09,28.4) 接 F 层 GND 铺铜。
3. **重布线**（离线栅格 A* + `r4_router.py`，74 删除 / 78 新线 / 5 新孔）：
   - J5 新焊盘引出：`SD_MISO`/`LCD_MOSI`/`LCD_SCLK`/`SD_CS` 从顶部横排向下绕过连接器内区接回原干线（L15/L16/F）；`3V3`（J5.4）改走 F 层短线接回既有 3V3 过孔 (57.65,23.5)（避免 LED3_K L18 冲突）；`SD_CS` 仍由 R33→J5.2→原 L16 干线；
   - `4G_TXD_1V8` / `4G_RXD_1V8`（原 F 层走线横穿新焊盘排）整段改线：RXD 沿 U8 排下缘 F 层绕行（45.15→41.9），TXD 经过孔 (62.4,19.25) 下 L16 走 J5 体内侧绕行到原过孔 (34.65,24.75)；
   - 删除旧 J5 焊盘/旧 R33 的残留铜与 6 个旧过孔；旧 `3V3` B 层链（供 C39/LED4）保持不动。
4. **丝印**：J5 位号随器件对齐 rot-90 并移到 (51.0, 26.0)；R33→(72.0, 30.2)、TP10→(72.6, 33.5) 避开新 J5 焊盘/板边；125/125 位号角度对齐。

**关键坑**：
- EDA `pcb_PrimitiveComponent.modify(rotation=90)` 实际方向与 `r4_plan` 的 `d=nrot-orot` 约定相反：J5 需设 **270** 才得到卡口朝下（设 90 会卡口朝上顶到 U8 侧）；
- 新 J5 定位孔 (63.25,32.1) 与 SW1 背面定位孔 (62.5,31.8) 间距不足（Safe Spacing 报错）→ 中心右/下微调到 (60.8,26.5)，两孔净距 >0.45 mm；同时避开 PWR_EN L16 (v=33.25) 与 pad10–SD_MISO 干线净距；
- J5 本体长 14.5 mm，rot270 后本体一直延伸到板底边 v=36.2（略出 0.1 mm 属连接器口沿），因此 R33 放在原下角 (67.5,34.8) 会落在连接器本体底下 → 改放右缘 (72,28)；
- 3V3 不能在新焊盘排内打孔（LED3_K L18 在 v=21.25 横穿整排下方）→ 改接既有 3V3 过孔；
- 同一会话 apply 后立刻 DRC 报 8 条 No Connection 属铺铜连通性缓存未刷新，**重开新会话复验即 0**。

**终态复验（新会话）**：125 件 / 524 焊盘 / **1597 线 / 244 孔** / 4 铺铜；**DRC total 0**（`evidence/drc_final.json`）；Protel2 网表 80 网 392 脚 **0 差**（`evidence/netlist_compare.json`）；位号 125/125 对齐（`r4_align_designators.js` changed=[]）；`evidence/render_exact_*.png` 与 `evidence/pcb_3d_{front,back}.png` 已按 R6 重出。
**遗留（未改）**：SW1 拨片方向、SIM 座开口/接地焊盘间隙、屏下 C35/C36 微越界（用户后续另行确认再动）；其余非 DRC 功能项同 §14。
