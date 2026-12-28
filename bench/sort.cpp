#include <algorithm>
#include <cstdio>
#include <cstdint>
#include <vector>
int main() {
    std::vector<int64_t> xs;
    int64_t x = 123456789;
    for (int i = 0; i < 200000; i++) {
        x = (x * 1103515245 + 12345) % 2147483648LL;
        xs.push_back(x % 1000000);
    }
    std::sort(xs.begin(), xs.end());
    printf("%lld %lld %zu\n", (long long) xs[0], (long long) xs[199999], xs.size());
    return 0;
}
