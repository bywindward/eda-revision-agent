# 走线体检报告 — r11_dump_h.json

comps=143 pads=581 lines=1901 vias=321

## [A1] 高 · 异网走线穿过两焊盘之间（4）
- C4    C0603              穿过=VSYS_SW        w=10mil 焊盘网=GND,3V3 x1
- R19   R0402              穿过=GND            w=10mil 焊盘网=BAT+,VBAT_SENSE x1
- R38   R0402              穿过=GND            w=10mil 焊盘网=LED1_GATE,3V3 x1
- SW5   SW-SMD_L3.9-W3.0-P4.45 穿过=PWR_GATE       w=10mil 焊盘网=KEY,GND x1

## [A2] 中 · 同网走线穿过两焊盘之间（2）
- F1    F1206              穿过=VUSB           w=10mil 焊盘网=VBUS,VUSB x1
- R6    R0402              穿过=3V3            w=10mil 焊盘网=VOUT_FB,3V3 x1

## [A1v] 中 · 过孔落在两焊盘咽喉区（1）
- C18   C1206              穿过=3V3            w=0mil 焊盘网=GND,VSYS_SW x1

## [A3] 高 · 同网两焊盘贴边/重叠(≤0.08mm，靠铜皮窄颈连通)（1）
- LCD_BK_SW: Q3.3↔R27.2 gap=-0.038mm L2

## [B1] 中 · 过孔落在焊盘内(无塞孔工艺易吸锡)（30）
- C40.1 padNet=VSYS viaNet=VSYS (64.40,27.50) 同网=True
- C41.2 padNet=GND viaNet=GND (14.15,10.00) 同网=True
- C6.1 padNet=3V3 viaNet=3V3 (28.65,23.25) 同网=True
- FB1.1 padNet=3V3_GNSS_IN viaNet=3V3_GNSS_IN (1.90,1.50) 同网=True
- J1.B4A9 padNet=VBUS viaNet=VBUS (38.40,29.00) 同网=True
- J3.C7 padNet=SIM_DATA viaNet=SIM_DATA (68.15,35.25) 同网=True
- LED2.1 padNet=LED2_K viaNet=LED2_K (68.65,18.25) 同网=True
- LED4.3 padNet=LED4_DIN viaNet=LED4_DIN (66.65,25.25) 同网=True
- Q10.1 padNet=PWR_GATE viaNet=PWR_GATE (67.15,27.50) 同网=True
- Q10.2 padNet=VSYS viaNet=VSYS (68.90,27.75) 同网=True
- Q10.3 padNet=VSYS_SW viaNet=VSYS_SW (68.40,30.50) 同网=True
- Q11.1 padNet=KEY_G viaNet=KEY_G (58.40,31.00) 同网=True
- Q8.1 padNet=3V3 viaNet=3V3 (65.20,13.60) 同网=True
- Q9.1 padNet=NPN_B viaNet=NPN_B (59.15,26.50) 同网=True
- R51.1 padNet=3V3 viaNet=3V3 (7.40,10.75) 同网=True
- R54.1 padNet=VSYS viaNet=VSYS (63.40,33.00) 同网=True
- R57.2 padNet=GNSS_PWR_B viaNet=GNSS_PWR_B (2.40,15.00) 同网=True
- R61.1 padNet=LED4_K viaNet=LED4_K (21.65,15.25) 同网=True
- R61.2 padNet=LED4_DIN viaNet=LED4_DIN (21.65,14.50) 同网=True
- SW5.2 padNet=GND viaNet=GND (66.05,29.32) 同网=True
- U14.3 padNet=KEY viaNet=KEY (62.90,28.50) 同网=True
- U14.5 padNet=VSYS viaNet=VSYS (62.15,30.75) 同网=True
- U15.4 padNet=4G_LED_1V8 viaNet=4G_LED_1V8 (18.40,10.25) 同网=True
- U15.6 padNet=VCCA_1V8 viaNet=VCCA_1V8 (17.90,14.25) 同网=True
- U5.21 padNet=GNSS_RXD viaNet=GNSS_RXD (25.90,6.00) 同网=True
- U8.29 padNet=4G_GPS_TX_1V8 viaNet=4G_GPS_TX_1V8 (66.15,9.75) 同网=True
- U8.60 padNet=USB_MOD_DM viaNet=USB_MOD_DM (64.40,13.25) 同网=True
- U8.61 padNet=USB_MOD_VBUS viaNet=USB_MOD_VBUS (63.90,12.00) 同网=True
- U8.76 padNet=4G_LED_1V8 viaNet=4G_LED_1V8 (55.65,8.75) 同网=True
- U8.82 padNet=4G_BOOT viaNet=4G_BOOT (62.15,12.75) 同网=True

## [C1] 高 · 大电流网线宽<20.0mil(含内层占比)（6）
- BAT+: 25段 73.3mm 内层82% 宽10~10mil → 载流≈外0.88A/内0.44A(1oz,ΔT10℃)
- SW_L1: 12段 8.3mm 内层0% 宽10~10mil → 载流≈外0.88A/内0.44A(1oz,ΔT10℃)
- SW_L2: 6段 13.1mm 内层62% 宽10~10mil → 载流≈外0.88A/内0.44A(1oz,ΔT10℃)
- VSYS: 38段 56.1mm 内层0% 宽10~10mil → 载流≈外0.88A/内0.44A(1oz,ΔT10℃)
- VSYS_SW: 75段 138.9mm 内层59% 宽10~10mil → 载流≈外0.88A/内0.44A(1oz,ΔT10℃)
- VUSB: 26段 63.9mm 内层69% 宽10~10mil → 载流≈外0.88A/内0.44A(1oz,ΔT10℃)

## [C2] 中 · 电源过孔无走线连接(可能接铺铜/或断)（1）
- 3V3: 39孔中 26 孔deg<=1 ['(19.95,21.37)', '(18.05,27.00)', '(8.10,12.60)', '(8.11,10.60)', '(56.72,10.58)', '(27.96,21.40)', '(43.72,28.41)', '(33.21,27.11)', '(23.40,28.39)', '(39.12,21.77)', '(6.28,8.41)', '(33.35,2.43)']

## [D1] 低 · 细线(<8mil)（6）
- USB_MOD_DP: 40段 83.4mm
- LED2_K: 31段 48.4mm
- SIM_DATA: 20段 31.9mm
- GND: 2段 0.3mm
- USB_DP: 2段 0.3mm
- VCC_RF: 2段 0.3mm

## [E1] 中 · 射频网络打过孔/走内层（2）
- 4G_ANT: 7.1mm 2孔 层[1, 15]
- GNSS_ANT: 17.9mm 2孔 层[1, 17]

## [F1] 低 · 悬空残桩端点（6）
- GND L2 (50.6,19.99) w=10
- VBUS L1 (33.97,30.2) w=10
- VSYS_SW L2 (4.98,23.45) w=10
- VSYS_SW L1 (67.9,31) w=10
- GND L1 (60.81,27.3) w=10
- 3V3 L17 (30.9,24.25) w=10

## [G1] 信息 · 线长 Top10（10）
- GND: 220.1mm vias=73 层[1, 2, 16, 17, 18]
- USB_MOD_DP: 141.8mm vias=4 层[1, 2, 16, 17]
- VSYS_SW: 138.9mm vias=7 层[1, 2, 15, 16, 17]
- VCCA_1V8: 100.7mm vias=7 层[1, 2, 15, 16, 17]
- 3V3: 97.9mm vias=39 层[1, 2, 16, 17]
- BAT+: 73.3mm vias=3 层[1, 2, 15, 16]
- 4G_GNSS_EN: 71.2mm vias=2 层[1, 2, 17]
- 4G_RESET: 69.9mm vias=3 层[1, 2, 18]
- GNSS_TXD_1V8: 68.1mm vias=2 层[1, 16]
- IMU_SCL: 66.7mm vias=4 层[1, 2, 15, 18]

## [H1] 低 · 线段偏离45°网格(>3°，长≥0.5mm；多为焊盘扇出)（31）
- 4G_RX_MCU L17 len=0.65 偏5° (34.57,31.00)->(34.15,30.50)
- LED1_K L2 len=0.74 偏8° (68.60,15.41)->(68.15,16.00)
- VBUS L1 len=0.67 偏4° (39.91,31.69)->(39.40,31.25)
- VBUS L1 len=1.05 偏5° (33.65,27.75)->(33.55,28.80)
- LED2_K L2 len=0.79 偏7° (26.12,24.10)->(26.90,24.00)
- LCD_SCLK L1 len=1.05 偏3° (48.39,21.20)->(48.45,22.25)
- 3V3 L2 len=0.60 偏10° (65.79,13.70)->(65.20,13.60)
- 4G_BOOT_ESP L2 len=0.67 偏10° (65.79,11.80)->(65.40,11.25)
- 4G_BOOT L2 len=0.74 偏8° (68.40,12.25)->(68.99,11.80)
- 3V3 L2 len=0.90 偏10° (63.29,15.70)->(63.45,16.59)
- 4G_RST_ESP L1 len=1.40 偏4° (49.15,11.25)->(47.75,11.15)
- LCD_BK_SW L2 len=0.99 偏12° (40.52,18.55)->(41.49,18.35)
- IO3_KEY L1 len=0.62 偏6° (32.01,20.02)->(32.40,20.50)
- VSYS L2 len=1.08 偏8° (58.40,7.00)->(57.54,7.65)
- VSYS L2 len=0.73 偏12° (57.54,7.65)->(58.15,7.25)
- VSYS L2 len=1.38 偏4° (70.40,26.75)->(69.35,27.65)
- ECJ_OUT L2 len=1.00 偏6° (61.25,28.00)->(61.15,29.00)
- KEY_G L2 len=1.07 偏3° (58.36,31.05)->(57.65,30.25)
- VSYS L1 len=1.12 偏18° (64.15,28.75)->(65.15,28.25)
- USB_MOD_DP L2 len=0.74 偏3° (11.14,8.20)->(10.65,8.75)
- USB_MOD_DP L1 len=1.25 偏5° (62.90,13.25)->(63.00,14.50)
- TXS_B2 L2 len=1.06 偏7° (16.53,14.30)->(16.65,13.25)
- LED4_DIN L2 len=0.65 偏6° (21.40,12.09)->(21.90,12.50)
- GNSS_PWR_GATE L2 len=0.71 偏6° (1.45,11.45)->(1.90,12.00)
- GNSS_PWR_GATE L2 len=0.65 偏6° (4.90,15.50)->(5.40,15.91)
- GNSS_PWR_B L2 len=0.76 偏9° (4.45,11.64)->(4.90,12.25)
- 3V3 L2 len=0.71 偏6° (3.35,11.45)->(3.90,11.00)
- VCCA_1V8 L2 len=0.59 偏5° (14.65,10.50)->(14.20,10.88)
- VCCA_1V8 L2 len=1.12 偏6° (14.90,11.75)->(14.20,10.88)
- KEY_RD L2 len=1.14 偏3° (51.65,31.75)->(50.80,32.51)
- ...共41段

## [I1] 信息 · 单脚网 / 无走线网(非铺铜)（2）
- 单脚: []
- 无走线: []
