#include <cstdio>
#include <cstdint>
#include <string>
#include <unordered_map>
int main() {
    std::unordered_map<std::string, int64_t> scores;
    for (int64_t i = 0; i < 20000; i++) scores["key" + std::to_string(i)] = i;
    int64_t total = 0;
    for (int64_t i = 0; i < 20000; i++) total += scores["key" + std::to_string(i)];
    printf("%lld\n", (long long) total);
    return 0;
}
