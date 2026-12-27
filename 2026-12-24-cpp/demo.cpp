// 관찰용 드라이버: 할당 명령을 파일에서 읽어 Arena에 차례로 요청하고,
// 매번 반환 주소(첫 할당 대비 오프셋)와 MemoryUsage()를 출력한다.
// 사용법: demo <명령 파일>
//   명령 파일 형식: 한 줄에 "A <bytes>"(Allocate) 또는 "AL <bytes>"(AllocateAligned). #으로 시작하면 무시.
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>

#include "util/arena.h"

int main(int argc, char** argv) {
  if (argc < 2) {
    std::cerr << "usage: demo <commands-file>\n";
    return 1;
  }
  std::ifstream in(argv[1]);
  if (!in) {
    std::cerr << "cannot open " << argv[1] << "\n";
    return 1;
  }
  leveldb::Arena arena;
  std::string line;
  uintptr_t prev = 0;
  int step = 0;
  while (std::getline(in, line)) {
    if (line.empty() || line[0] == '#') continue;
    std::istringstream ss(line);
    std::string op;
    size_t bytes = 0;
    if (!(ss >> op >> bytes)) continue;
    char* p = (op == "AL") ? arena.AllocateAligned(bytes) : arena.Allocate(bytes);
    uintptr_t addr = reinterpret_cast<uintptr_t>(p);
    long long diff = (step == 0) ? 0 : static_cast<long long>(addr - prev);
    std::printf("#%-2d %-2s %5zu  addr%%8=%zu  prev_addr와의 차이=%lld  MemoryUsage=%zu\n",
                ++step, op.c_str(), bytes, static_cast<size_t>(addr % 8), diff,
                arena.MemoryUsage());
    prev = addr;
  }
  return 0;
}
