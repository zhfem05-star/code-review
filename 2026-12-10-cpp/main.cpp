// order_rollup.cpp — 일일 주문 파일을 읽어 고객별 결제 금액 상위 N명을 출력한다.
// 사용법: ./order_rollup <orders.csv> <top_n>
#include <algorithm>
#include <fstream>
#include <iostream>
#include <map>
#include <sstream>
#include <string>
#include <unordered_map>
#include <vector>

struct Order {
    std::string orderId;
    std::string customerId;
    float amount;
    std::string status;
};

std::vector<std::string> splitCsv(const std::string& line) {
    std::vector<std::string> fields;
    std::stringstream ss(line);
    std::string field;
    while (std::getline(ss, field, ',')) {
        fields.push_back(field);
    }
    return fields;
}

// 같은 order_id가 여러 번 오면 나중에 온 줄이 최신 상태다.
std::vector<Order> loadOrders(const std::string& path) {
    std::ifstream in(path);
    std::vector<Order> orders;
    std::unordered_map<std::string, Order*> byId;

    std::string line;
    std::getline(in, line);  // 헤더 건너뛰기
    while (std::getline(in, line)) {
        if (line.empty()) continue;
        auto f = splitCsv(line);
        if (f.size() != 4) {
            std::cerr << "skip malformed line: " << line << "\n";
            continue;
        }
        Order o{f[0], f[1], std::stof(f[2]), f[3]};

        auto it = byId.find(o.orderId);
        if (it != byId.end()) {
            *(it->second) = o;
        } else {
            orders.push_back(o);
            byId[o.orderId] = &orders.back();
        }
    }
    return orders;
}

std::map<std::string, float> totalByCustomer(const std::vector<Order>& orders) {
    std::map<std::string, float> totals;
    for (const auto& o : orders) {
        if (o.status != "PAID") continue;
        totals[o.customerId] += o.amount;
    }
    return totals;
}

void printTop(std::map<std::string, float> totals, int n) {
    std::vector<std::pair<std::string, float>> sorted(totals.begin(), totals.end());
    std::sort(sorted.begin(), sorted.end(),
              [](const auto& a, const auto& b) { return a.second >= b.second; });
    for (int i = 0; i < n; ++i) {
        std::cout << i + 1 << "\t" << sorted[i].first << "\t" << sorted[i].second << "\n";
    }
}

int main(int argc, char* argv[]) {
    if (argc < 3) {
        std::cerr << "usage: " << argv[0] << " <orders.csv> <top_n>\n";
        return 1;
    }
    auto orders = loadOrders(argv[1]);
    auto totals = totalByCustomer(orders);
    std::cout << "orders=" << orders.size() << " customers=" << totals.size() << "\n";
    printTop(totals, std::stoi(argv[2]));
    return 0;
}
