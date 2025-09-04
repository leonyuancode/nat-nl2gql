dct = {"0": 25, "1": 47, "2": 64, "3": 30, "4": 15, "5": 3}
# for k, v in dct.items():
#     print(k)
#     print(v / 179)

dct1 = {"0": 172, "1": 378, "2": 414, "3": 194, "4": 62, "5": 9}
for k, v in dct1.items():
    print(k)
    print((v - dct[k]) / v)
