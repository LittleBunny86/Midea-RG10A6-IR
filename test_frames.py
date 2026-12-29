from rg10 import cool, expand, COMMANDS

assert cool(22, 37) == (bytes.fromhex("B24D9F60708F"),) * 2 + (bytes.fromhex("D525000000FA"),)
assert cool(16)[2].hex() == "d5660010004b"
assert cool(17)[2].hex() == "d5660000003b"
assert expand(COMMANDS["off"]).hex() == "b24d7b84e01f"
seen = set()
for temp in range(16, 31):
    for fan in [*range(1, 101), "auto"]:
        main, repeat, ext = cool(temp, fan)
        assert main == repeat and len(main) == len(ext) == 6
        assert all(main[i] ^ main[i+1] == 255 for i in (0, 2, 4))
        assert sum(ext[:5]) % 256 == ext[5]
        assert main[2] == (191 if fan == "auto" else 255 if fan <= 20 else 159 if fan <= 40 else 95 if fan <= 60 else 63)
        seen.add((main, ext))
assert len(seen) == 1515
print("1515 unique cooling settings passed")
