def sieve(n):
    flags = bytearray(n + 1)
    count = 0
    i = 2
    while i <= n:
        if flags[i] == 0:
            count += 1
            j = i * i
            while j <= n:
                flags[j] = 1
                j = j + i
        i += 1
    return count

print(sieve(3000000))
