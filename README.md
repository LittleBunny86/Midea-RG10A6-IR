# Midea RG10A6(B2S)BGEF · 美的空调红外编码

Generate cooling payloads for 16–30 °C and 1–100% fan or auto. The 22 °C / 37% example worked on one physical AC. Other settings follow the observed pattern. No transmitter driver is included.

根据遥控器采样整理。制冷 22°C、风速 37% 的生成指令已在一台空调上实测成功。其余组合按规律生成，未逐项实机验证。输出为十六进制数据帧，不能直接当作红外脉冲或 Base64 学习码发送。

## Quick start · 快速开始

Python 3.8+ · 无需第三方依赖 / standard library only

```sh
python3 rg10.py 22 37
python3 rg10.py 16 auto
python3 rg10.py off
python3 test_frames.py
```

22°C / 37% · 主帧两次，扩展帧一次 / main twice, then extension

```text
B2 4D 9F 60 70 8F
B2 4D 9F 60 70 8F
D5 25 00 00 00 FA
```

## Home Assistant

在「开发者工具 → 模板」粘贴 [cooling.jinja](cooling.jinja)，先对照上面的三行输出。修改开头的 t（整数温度）和 f（整数百分比或 'auto'）。例如 t = 16、f = 'auto' 时末行应为 D5 66 00 10 00 4B。

Paste the template into Developer Tools → Template. Edit t and f, then compare with the Python output. This preview has not been tested inside HA. To transmit from HA or ESP32, use a compatible encoder or capture carrier frequency, bit order, mark/space durations and frame gaps with suitable equipment. These transport details are not established here.

模板只预览数据，尚未在 HA 内测试。实际发射还需确认载波、位序、脉冲宽度和帧间隔。请勿直接将这些字节填入 remote.send_command。

## Cooling protocol · 制冷格式

主帧 / main = `B2 4D G ~G T ~T`. Each complement is 8-bit (255 − byte). 温度从 16 到 30°C 依次取 T，风速按下表选 G。

```text
°C  16 17 18 19 20 21 22 23 24 25 26 27 28 29 30
T   00 00 10 30 20 60 70 50 40 C0 D0 90 80 A0 B0
```

| Fan 风速 | G | S |
|---|---|---|
| 1–20% | FF | 01–14 |
| 21–40% | 9F | 15–28 |
| 41–60% | 5F | 29–3C |
| 61–100% | 3F | 3D–64 |
| Auto 自动 | BF | 66 |

扩展帧 / extension = `D5 S 00 F 00 C`. S is the numeric percentage (37 decimal = 25 hex), or 102 for auto. F is hex 10 only at 16°C, otherwise 00. C is the low byte of the sum of the first five bytes.

16°C 与 17°C 主帧相同，靠 F 区分。校验取前五字节相加的低八位。自动风速下，16°C 的扩展帧为 `D5 66 00 10 00 4B`，17°C 为 `D5 66 00 00 00 3B`。

## Buttons · 独立按键

| CLI | Function 功能 | Hex 简码 |
|---|---|---|
| off | Power off 关机 | B27BE0 |
| led | Display 灯光 | B9F509 |
| swing_on | Start swing 开扫风 | B9F504 |
| swing_off | Stop swing 停扫风 | B9F505 |
| pos1 | Position 1 固定风向 | B9F52A |
| pos2 | Position 2 **推算，未采样 / inferred** | B9F52B |
| pos3 | Position 3 | B9F52C |
| pos4 | Position 4 | B9F52D |
| pos5 | Position 5 | B9F52E |

Each button command prints one expanded payload, e.g. `python3 rg10.py off` → `B2 4D 7B 84 E0 1F`. 每字节后插入反码，输出单帧，不指定按键重复次数。

## Validation · 验证

The Python checks cover 1,515 distinct settings, frame integrity, fan boundaries and reference examples. 软件测试不等于全机型兼容。欢迎在 Issues 提供遥控器型号、空调型号、设定值、采样波形和实际响应。Please remove credentials, device IDs and personal information before sharing captures.
