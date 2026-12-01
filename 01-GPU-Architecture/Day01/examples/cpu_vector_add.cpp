
#include <cstddef>
#include <iostream>
#include <vector>

void vector_add(const std::vector<float>& a, const std::vector<float>& b,
                std::vector<float>& result) {
    // The caller creates three equally sized buffers.
    for (std::size_t i = 0; i < a.size(); ++i) {
        result[i] = a[i] + b[i];
    }
}

int main() {
    const std::vector<float> a{1.0f, -2.0f, 3.0f, 4.0f, 0.0f};
    const std::vector<float> b{10.0f, 5.0f, -3.0f, 0.5f, -1.0f};
    const std::vector<float> expected{11.0f, 3.0f, 0.0f, 4.5f, -1.0f};
    std::vector<float> result(a.size());

    vector_add(a, b, result);
    if (result != expected) {
        std::cerr << "Vector addition failed\n";
        return 1;
    }

    for (float value : result) {
        std::cout << value << ' ';
    }
    std::cout << "\nCorrectness: PASS\n";
}
