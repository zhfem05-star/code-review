import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;

/*
 * RateLimiter.java 발췌의 로직(SmoothBursty)을 가짜 시계로 그대로 옮긴 실험용 시뮬레이터.
 * 실제 sleep 없이, input.txt에 적은 "도착 시각"마다 acquire를 호출했을 때
 * 각 호출이 얼마나 기다리는지와 내부 상태를 출력한다.
 *
 * 실행: javac Sim.java && java Sim input.txt
 *
 * input.txt 형식
 *   첫 번째 유효 줄: 초당 허용 개수(qps)
 *   이후 줄:          <도착 시각(초)> <요청 permit 수>
 *   '#' 뒤는 주석, 빈 줄은 무시
 */
public class Sim {
    static final double MICROS_PER_SEC = 1_000_000.0;

    // ---- SmoothRateLimiter 필드 ----
    static double storedPermits;
    static double maxPermits;
    static double stableIntervalMicros;
    static long nextFreeTicketMicros = 0L;
    static final double maxBurstSeconds = 1.0; // RateLimiter.create(qps) 기본값

    // ---- create(qps) → setRate(qps) 와 같은 초기화 (시각 0에서) ----
    static void setRate(double qps, long nowMicros) {
        resync(nowMicros);
        stableIntervalMicros = MICROS_PER_SEC / qps;
        double oldMaxPermits = maxPermits;
        maxPermits = maxBurstSeconds * qps;
        storedPermits = (oldMaxPermits == 0.0) ? 0.0 : storedPermits * maxPermits / oldMaxPermits;
    }

    // ---- 발췌 코드와 같은 로직 ----
    static long reserveEarliestAvailable(int requiredPermits, long nowMicros) {
        resync(nowMicros);
        long returnValue = nextFreeTicketMicros;
        double storedPermitsToSpend = Math.min(requiredPermits, storedPermits);
        double freshPermits = requiredPermits - storedPermitsToSpend;
        long waitMicros = 0L /* SmoothBursty.storedPermitsToWaitTime */
                + (long) (freshPermits * stableIntervalMicros);
        nextFreeTicketMicros = saturatedAdd(nextFreeTicketMicros, waitMicros);
        storedPermits -= storedPermitsToSpend;
        return returnValue;
    }

    static void resync(long nowMicros) {
        if (nowMicros > nextFreeTicketMicros) {
            double newPermits = (nowMicros - nextFreeTicketMicros) / stableIntervalMicros;
            storedPermits = Math.min(maxPermits, storedPermits + newPermits);
            nextFreeTicketMicros = nowMicros;
        }
    }

    static long reserveAndGetWaitLength(int permits, long nowMicros) {
        long momentAvailable = reserveEarliestAvailable(permits, nowMicros);
        return Math.max(momentAvailable - nowMicros, 0);
    }

    static long saturatedAdd(long a, long b) {
        long r = a + b;
        if (((a ^ r) & (b ^ r)) < 0) return r < 0 ? Long.MAX_VALUE : Long.MIN_VALUE;
        return r;
    }

    public static void main(String[] args) throws Exception {
        if (args.length < 1) {
            System.err.println("사용법: java Sim <input.txt>");
            System.exit(1);
        }
        List<String> lines = Files.readAllLines(Path.of(args[0]));
        boolean rateSet = false;
        for (String raw : lines) {
            String line = raw.split("#", 2)[0].trim();
            if (line.isEmpty()) continue;
            String[] parts = line.split("\\s+");
            if (!rateSet) {
                double qps = Double.parseDouble(parts[0]);
                setRate(qps, 0L);
                rateSet = true;
                System.out.printf("qps=%.2f, maxPermits=%.2f, stableInterval=%.3fs%n",
                        qps, maxPermits, stableIntervalMicros / MICROS_PER_SEC);
                System.out.printf("%-8s %-8s %-10s %-12s %-14s%n",
                        "도착(s)", "permits", "대기(s)", "통과 시각(s)", "stored(호출 후)");
                continue;
            }
            long nowMicros = (long) (Double.parseDouble(parts[0]) * MICROS_PER_SEC);
            int permits = Integer.parseInt(parts[1]);
            long wait = reserveAndGetWaitLength(permits, nowMicros);
            System.out.printf("%-8.2f %-8d %-10.3f %-12.3f %-14.3f%n",
                    nowMicros / MICROS_PER_SEC, permits, wait / MICROS_PER_SEC,
                    (nowMicros + wait) / MICROS_PER_SEC, storedPermits);
        }
    }
}
