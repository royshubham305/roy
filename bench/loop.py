s = 0
i = 0
while i < 30000000:
    s = (s * 31 + i) % 1000000007
    i = i + 1
print(s)
