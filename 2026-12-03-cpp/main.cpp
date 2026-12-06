#include <algorithm>
#include <fstream>
#include <iostream>
#include <map>
#include <mutex>
#include <sstream>
#include <string>
#include <thread>
#include <vector>

struct PathStats {
    long long count = 0;
    long long latencySum = 0;
};

std::map<std::string, PathStats> g_stats;
std::mutex g_mutex;
long long g_errorCount = 0;

void processChunk(std::vector<std::string> lines, size_t begin, size_t end) {
    for (size_t i = begin; i < end; ++i) {
        std::istringstream iss(lines[i]);
        std::string ts, method, path, statusStr, latencyStr;
        iss >> ts >> method >> path >> statusStr >> latencyStr;

        int status = std::stoi(statusStr);
        long long latency = std::stoll(latencyStr);

        if (status >= 500) {
            ++g_errorCount;
        }

        std::lock_guard<std::mutex> lock(g_mutex);
        PathStats& s = g_stats[path];
        s.count += 1;
        s.latencySum += latency;
    }
}

int main(int argc, char* argv[]) {
    if (argc < 2) {
        std::cerr << "usage: " << argv[0] << " <access_log> [top_n]\n";
        return 1;
    }
    std::ifstream in(argv[1]);
    if (!in) {
        std::cerr << "cannot open " << argv[1] << "\n";
        return 1;
    }
    int topN = argc > 2 ? std::stoi(argv[2]) : 5;

    std::vector<std::string> lines;
    std::string line;
    while (std::getline(in, line)) {
        lines.push_back(line);
    }

    unsigned nThreads = std::max(1u, std::thread::hardware_concurrency());
    size_t chunk = lines.size() / nThreads;
    std::vector<std::thread> workers;
    workers.reserve(nThreads);
    for (unsigned t = 0; t < nThreads; ++t) {
        size_t begin = t * chunk;
        size_t end = (t == nThreads - 1) ? lines.size() : begin + chunk;
        workers.emplace_back(processChunk, lines, begin, end);
    }
    for (auto& w : workers) {
        w.join();
    }

    std::vector<std::pair<std::string, PathStats>> sorted(g_stats.begin(), g_stats.end());
    std::sort(sorted.begin(), sorted.end(), [](const auto& a, const auto& b) {
        return a.second.count > b.second.count;
    });

    std::cout << "total requests: " << lines.size() << "\n";
    std::cout << "5xx errors: " << g_errorCount << "\n";
    for (int i = 0; i < topN; ++i) {
        const auto& [path, s] = sorted[i];
        long long avg = s.latencySum / s.count;
        std::cout << path << "\tcount=" << s.count << "\tavg_ms=" << avg << "\n";
    }
    return 0;
}
