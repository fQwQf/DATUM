# Para Book Lite (A14) 参考主板的台架开机按键

RK3588 参考板新增一对常开干接点测试焊盘。维修台架可以从背面接触 TP25 与 TP26，模拟一次按键；板面只增加两个 0402 元件，无需占用电池舱安装连接器。这一电路位于参考板，整机键盘的电源键排线与 248 × 64 mm 短板仍待集成。[KiCad 主工程](../../A14/pcb/DATUM-A14-RK3588.kicad_pro) · [电源子页](../../A14/pcb/RK806-memory-power.kicad_sch)

![从焊盘面观察的实际 PCB 铜层和测试点，坐标单位毫米](a14-power-key.png)

## 电路与装配决定

- **按键输入。** U20.4（PWRON）与 TP25 相连，TP26 接地。两个裸铜盘直径均为 1.00 mm，中心距 2.54 mm。触点闭合时将 PWRON 拉低，释放后由芯片内部约 45 kΩ 电阻上拉至 VCCA。C216 在引脚附近对地接 1 nF，复用板上既有电容料号。去抖时间由 PMIC 配置决定。见原厂数据手册第 16、25 页及友善电子参考图第 16 页。[瑞芯微 RK806 手册](https://www.rockchip.fr/RK806%20datasheet%20V1.0.pdf) · [CM3588 Plus 2404 原理图](https://wiki.friendlyelec.com/wiki/images/2/2b/CM3588_Plus_2404_SCH.pdf)
- **台架采用按键启动。** R205 用 0 Ω 将 U20.32（VDC）固定为低，便于把首次起动归因于按键，避免 VDC 高电平触发另一种启动方式。R205 可拆，日后接适配器检测须先改配此支路。单颗 RK806-1 的 SYNC、SYNC_CLK 按参考图标为有意悬空。若改为双 PMIC，两个同步引脚须连接主从器件。[原厂手册第 26、31 页](https://www.rockchip.fr/RK806%20datasheet%20V1.0.pdf)
- **首件上电条件。** 按键验收时尚缺的 U20.52/.53（VCC1）及 U20.33/.34（VCC2）已在后续版接入本地 4 V 并配备去耦。上游来源、输出功率级与复位链仍待完成。首启验证需记录 PWRON、EXT_EN、各路电压与 RESETB 波形。[当前电源输入与 ERC 报告](a14-pmic-inputs.md)

## 小批物料

2026-12-09 查到的贸泽中国人民币目录价。电阻与电容均可按 1 只剪切带购买。试产可向大陆贴片厂按同料号领料。表中为公开物料价格，运费、贴片费和探针工装另计。

| 位号 | 料号与规格 | 每板 | 1 只单价 | 10 只单价 |
|---|---|---:|---:|---:|
| C216 | KEMET C0402C102J5GACTU，0402，1 nF，50 V，C0G，±5% | 1 | ¥0.90965 | ¥0.52884 |
| R205 | YAGEO RC0402JR-070RL，0402，0 Ω | 1 | ¥0.90965 | ¥0.06667 |
| TP25、TP26 | PCB 背面铜盘和阻焊开窗 | 2 | 无采购件 | 无采购件 |

做一板、各买一只约 **¥1.82**。做五板时，各买十只共 **¥5.96**，比只买五套约 ¥9.10 更便宜，剩余五套可作备品。十套折合每板 ¥0.60。[电容报价](https://www.mouser.cn/c/?q=C0402C102J5GACTU) · [跳线电阻报价](https://www.mouser.cn/c/?q=RC0402JR-070RL)

## 核验与交接

KiCad 9.0.2 从原理图重新导出网表并和 PCB 对照。按键电路验收时 ERC 错误由 30 降至 24，另有 3 个警告。减少的六项分别是 PWRON、VDC 各两项，以及两根单芯片同步引脚各一项。PCB 几何违规 0，原理图对板差异 0。86 个未接项均为既有内存网络，148 根内存信号的逐网状态与上次相同。[原始 ERC 报告](../../A14/verification/RK806-key-ERC.json) · [内存布线记录](a14-memory-routing.md)

从最终 Gerber 回读，TP25 和 TP26 均有铜盘和底层阻焊开窗，锡膏层无开口。在测试副本中切断 U20.4 和 U20.32 的第一段走线，DRC 的未接项由 86 增至 88，新增项正好是 PWRON_L 和 VDC_KEY_MODE。复核脚本输出仅供工程检查，完整投板包仍待电源与整板闭合。

```sh
python3 tools/verification/check_a14_power_key.py build/a14-power-key
kicad-cli sch erc --format json -o build/a14-power-key/erc.json A14/pcb/DATUM-A14-RK3588.kicad_sch
/usr/bin/python3 tools/verification/check_a14_memory.py build/a14-memory
```
