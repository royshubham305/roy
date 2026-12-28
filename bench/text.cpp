#include <cstdio>
#include <string>
int main() {
    std::string text;
    for (int i = 0; i < 50000; i++) text += "x";
    printf("%zu\n", text.size());
    return 0;
}
