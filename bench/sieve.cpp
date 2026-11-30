#include <cstdio>
#include <cstdint>
#include <cstdlib>

static int64_t sieve(int64_t n) {
    int64_t* flags = (int64_t*) calloc(n + 1, sizeof(int64_t));
    int64_t count = 0;
    int64_t i = 2;
    while (i <= n) {
        if (flags[i] == 0) {
            count = count + 1;
            int64_t j = i * i;
            while (j <= n) {
                flags[j] = 1;
                j = j + i;
            }
        }
        i = i + 1;
    }
    free(flags);
    return count;
}

int main() {
    printf("%lld\n", (long long) sieve(3000000));
    return 0;
}
