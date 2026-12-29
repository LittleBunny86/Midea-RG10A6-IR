"""Midea RG10A6(B2S)BGEF cooling payloads. Python 3.8+."""
import argparse

TEMP = bytes.fromhex("00 00 10 30 20 60 70 50 40 C0 D0 90 80 A0 B0")
COMMANDS = {"off": 0xB27BE0, "led": 0xB9F509,
            "swing_on": 0xB9F504, "swing_off": 0xB9F505}
# Position 2 is inferred from adjacent codes.
COMMANDS.update({f"pos{i}": 0xB9F529 + i for i in range(1, 6)})


def expand(code):
    return bytes(v for b in code.to_bytes(3, "big") for v in (b, b ^ 255))


def cool(temp, fan="auto"):
    if type(temp) is not int or not 16 <= temp <= 30:
        raise ValueError("Expected 16..30 °C")
    if fan == "auto":
        speed, group = 102, 0xBF
    elif type(fan) is int and 1 <= fan <= 100:
        speed = fan
        group = (0xFF, 0x9F, 0x5F, 0x3F)[min((fan - 1) // 20, 3)]
    else:
        raise ValueError("Expected auto or 1..100")
    main = expand(0xB20000 | group << 8 | TEMP[temp - 16])
    ext = bytes([0xD5, speed, 0, 16 if temp == 16 else 0, 0])
    return main, main, ext + bytes([sum(ext) & 255])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("setting", help="16..30 or " + ", ".join(COMMANDS))
    p.add_argument("fan", nargs="?", help="auto or 1..100")
    args = p.parse_args()
    try:
        if args.setting in COMMANDS:
            if args.fan is not None:
                p.error("Fan only applies to cooling")
            frames = [expand(COMMANDS[args.setting])]
        else:
            frames = cool(int(args.setting), "auto" if args.fan in (None, "auto") else int(args.fan))
        for frame in frames:
            print(frame.hex(" ").upper())
    except ValueError as err:
        p.error(str(err))
