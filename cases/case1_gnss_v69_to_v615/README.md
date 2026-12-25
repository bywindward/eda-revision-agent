# Case 1 · GNSS 追踪板：原生 V69 工程回填 V6.15（13P 原屏）并 DRC 清零

> 实测日期：2026-12-25
> 环境：嘉立创EDA专业版 4.1.128（`lceda-pro` CLI，headless 会话）+ 无头 JS API
> 结果：**DRC total 0**（间距 0 / 未连接 0 / 网表错误 0），重新打开工程复验一致。

## 1. 场景

一块 6 层 GNSS 追踪板（ESP32-S3-WROOM-1U + ML307C 4G + E108 GNSS + LSM6DSV16X + MMC5983MA + 13P 裸屏）。
用户的两个约束：

1. 屏幕保持原来的 **13P 裸屏直焊**（机身上不增加屏模块/排母）；
2. 要继续用嘉立创EDA专用券 → 必须基于**原生**嘉立创EDA工程修改（不能用 KiCad 导入工程）。

原生的 `GNSS_Board_V69` 是早期版本（J7 排母 + 器件封装与当前版差异大，未布线）。
本次任务：在原生工程里把器件/原理图/布局/走线**回填到 V6.15（13P 原屏）** 并清零 DRC。

## 2. 输入与输出

| 项 | 内容 |
|---|---|
| 输入工程 | 原始 `GNSS_Board_V69`（`.eprj3`，127 件器件、未布线；不在本仓库内） |
| 目标基准 | `STATE_V6.15_final.kicad_pcb`（13P、DRC 0）作为器件/布局/走线几何及网表基准 |
| 输出工程 | [`project/gnss_board_v69.eprj3`](project/gnss_board_v69.eprj3)（已可直接用嘉立创EDA专业版打开） |
| 输出统计 | 128 件 / 529 焊盘 / 951 走线 / 154 过孔 / 4 铺铜 / 83 网 |
| 规则 | 「自定义配置1」= 0.1 mm 间距（同 `GNSS_Board_V621_clean`） |
| 验证 | [`evidence/drc_summary.json`](evidence/drc_summary.json) + 重开复验；[`evidence/netlist_compare.json`](evidence/netlist_compare.json) |

## 3. 实际步骤（所有修改均在嘉立创EDA内完成）

1. **原理图换器件**（`sch_SourcePrimitiveComponent.replace`；引脚集不同时改 delete + create + wire）
   - 35 颗 0603 电阻 → 0402 对应立创料号；Q1 → AO3401A；SW1 → 卧贴 MSK-12C02；SW2/3/4 → TS-1140SP（并补 3/4 脚接线）；L2 → VLS6045EX-1R5N-H；TP1–TP10 → PG-F13653-0103T 贴片测试点。
   - BT1 连接器 → 改为两颗 1 脚测试点符号 BT1 / BT2，并经 PCB 对应两个电池焊盘（BAT+ @(33.5,78.3)、GND @(27.5,78.3)）。
   - 明细见 [`evidence/bom_changes.md`](evidence/bom_changes.md)。
2. **PCB 摆放与朝向校准**：按 V6.15 坐标摆件；利用实际焊盘位置反推朝向（U12/U13/Q 系列 180°、J6 90°、U1 位置补偿、J5 原点偏移）。
3. **移植走线/过孔/铺铜**：导入 V6.15 的 966 段线 / 148 孔 / 4 铺铜，修正 2 个移植过孔的网络（`SW_L2` → VSYS/BAT+）。
4. **★ 改写项目库封装源，对齐焊盘几何**
   - 现象：在无头会话里用 `pcb_PrimitivePad.modify/delete` 改器件焊盘，保存后重开会还原（不落盘）。
   - 生效路径：`lib_Footprint.openInEditor(uuid, lib)` → `waitForDocumentReady` → `sys_FileManager.getDocumentSource()` → 修改 `{"type":"PAD"}` 记录（`centerX/centerY`、`defaultPad.width/height/radius`、`padAngle`）→ `lib_Footprint.updateDocumentSource()` → `closeDocument()`。
   - 数据来源：KiCad 焊盘几何换算成 EDA 封装局部坐标（含 F 面 Y 镜像、旋转、`roundrect_rratio×200` 圆角值）。共对齐 27 个封装。
   - J5 封装按 **HYCW106-TF09-170B** 落位：信号 1–8、CD=G1、10=G2 锚点、11=G3 锚点，12/13 以 0.2mm 小焊盘叠在 10/11 上以保留原脚号；删除原封装的两个 Ø1.0 定位孔（会打到内层走线）。
5. **GND 缝合孔**：为 6 个原本只能靠铺铜连接的 GND 焊盘补 0.6/0.3 过孔（2 处用 B 面 0.2mm 短线接到过孔）。
6. **网表与 DRC 复验**：重开工程后 `pcb_Drc.checkDetailed()` → total 0；Protel 网表 83 网与 V6.15 逐脚比对 → 0 处意外差异（仅 3 项已知有意差异，见 `netlist_compare.json`）。

## 4. 可复核结果

```json
// evidence/drc_summary.json
{
  "rule": "自定义配置1",
  "components": 128,
  "pads": 529,
  "tracks": 951,
  "vias": 154,
  "pours": 4,
  "drc_total": 0,
  "drc_by": {}
}
```

- 网表：83 网；`netlist_compare.json` 中 `mismatches_excluding_intentional = 0`。
- 原始返回：`evidence/final_verify_raw.json`、`evidence/sync_bt_result_raw.json`、`evidence/netlist_eda_protel.txt`。

## 5. 复现方式

无头运行需要本机安装嘉立创EDA专业版，并使用其自带 CLI：

```powershell
# 1) 用无头会话打开工程（返回 sessionId）
lceda-pro.exe open --headless true --path "<repo>/cases/case1_gnss_v69_to_v615/project/gnss_board_v69.eprj3"

# 2) 执行 JS 脚本（示例：重新打开工程并跑 DRC/数量校验）
lceda-pro.exe invoke --session <sessionId> --code-file "<repo>/cases/case1_gnss_v69_to_v615/scripts/work_final_verify.js" --timeout 600000

# 3) 关闭会话
lceda-pro.exe session close --session <sessionId> --destroy true
```

> 也可以用 [`../../tools/run_work.py`](../../tools/run_work.py) 封装（先改脚本顶部的 `EXE` 路径）：
> `python tools/run_work.py cases/case1_gnss_v69_to_v615/project cases/case1_gnss_v69_to_v615/scripts/work_final_verify.js out.json`

`scripts/` 中保留了本次各阶段实际用的脚本与数据：

| 文件 | 作用 |
|---|---|
| `work_fp_write2.js` + `fp_targets3.json` | 27 个封装源焊盘/尺寸/角度/圆角对齐 |
| `work_fix_round2.js` | 修正 2 个过孔网络 + 改写 J5 焊盘为 HYCW106 几何 |
| `work_fix_round3.js` + `u1_pads_target.json` | U1 40 脚焊盘精修 + 删除 J5 两个多余定位孔 |
| `work_fix_nc.js` | 补 6 颗 GND 缝合过孔与 2 条 B 面短线 |
| `work_add_bt.js`、`work_sync_bt.js` | 原理图补 BT1/BT2 并同步到 PCB 电池焊盘 |
| `work_final_verify.js` | 最终重开校验（数量 + DRC） |
| `v615_port_data.json` | 从 V6.15 KiCad 板导出的走线/过孔/铺铜几何数据 |

> 说明：这些是本次实际执行的会话脚本（部分脚本含固定工程路径/依赖前序状态），不是一键 CLI 产品；工具化封装仍在进行中，详见根目录 README「状态」。

## 6. 下单/装配注意（与电气无关的实物差异）

- **J5 实物买 HYCW106-TF09-170B**（短体自弹 TF 座），不是原 V69 BOM 的 TF-012。
- **BT1 / BT2** 是电池焊盘位（C172771，2.0×1.25mm）：可 BOM 标注不贴、手工焊线，或贴该测试点。
- 其余换型：35 颗电阻→0402、Q1→AO3401A、SW1→C9900021285、SW2-4→C51927159、L2→C1849237、TP→C9900291780。
- 本板目前仅完成 EDA 内设计与 DRC 验证，**尚未打样/上电实测**。

## 7. 已知限制

- 网表有意差异：BT1/BT2 两颗新增电池焊盘符号；J5 的 12/13 号假焊盘挂 GND（叠在锚点上），用于保持原脚号；V6.15 的 J5 G1/G2/G3 对应本工程 CD/10/11。
- 工作流程强依赖本机 `lceda-pro` 4.1.128 的无头 JS API；更高版本需重新验证。
- 本项目不是“任意工程一键改版”的通用成品；目前是**真实案例验证 + 可复用方法/脚本**阶段。
