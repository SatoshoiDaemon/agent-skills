#include <atomic>
#include <chrono>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <thread>

struct Adjacent {
    std::atomic<std::uint64_t> value{0};
};

struct alignas(64) Padded {
    std::atomic<std::uint64_t> value{0};
};

template <typename Counter>
double run(std::uint64_t iterations, std::uint64_t (&values)[2]) {
    Counter counters[2];
    const auto start = std::chrono::steady_clock::now();
    std::thread first([&] {
        for (std::uint64_t i = 0; i < iterations; ++i) counters[0].value.fetch_add(1, std::memory_order_relaxed);
    });
    std::thread second([&] {
        for (std::uint64_t i = 0; i < iterations; ++i) counters[1].value.fetch_add(1, std::memory_order_relaxed);
    });
    first.join();
    second.join();
    const auto end = std::chrono::steady_clock::now();
    values[0] = counters[0].value.load(std::memory_order_relaxed);
    values[1] = counters[1].value.load(std::memory_order_relaxed);
    return std::chrono::duration<double, std::nano>(end - start).count();
}

int main(int argc, char** argv) {
    const std::uint64_t iterations = argc > 1 ? std::strtoull(argv[1], nullptr, 10) : 10000000ULL;
    if (iterations == 0 || iterations > 1000000000ULL) {
        std::cerr << "iterations must be between 1 and 1000000000\n";
        return 2;
    }
    std::uint64_t adjacent_counts[2]{0, 0};
    std::uint64_t padded_counts[2]{0, 0};
    const double adjacent_ns = run<Adjacent>(iterations, adjacent_counts);
    const double padded_ns = run<Padded>(iterations, padded_counts);
    if (adjacent_counts[0] != iterations || adjacent_counts[1] != iterations ||
        padded_counts[0] != iterations || padded_counts[1] != iterations) {
        std::cerr << "counter mismatch\n";
        return 1;
    }
    std::cout << "iterations_per_thread=" << iterations << '\n'
              << "adjacent_ns=" << adjacent_ns << '\n'
              << "padded_ns=" << padded_ns << '\n'
              << "assumption=64-byte separation is not universal; timing is machine-specific\n";
    return 0;
}
