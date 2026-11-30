#include <cstdio>
#include <cstdint>

int main() {
    int64_t s = 0;
    int64_t i = 0;
    while (i < 30000000) {
        s = (s * 31 + i) % 1000000007;
        i = i + 1;
    }
    printf("%lld\n", (long long) s);
    return 0;
}
