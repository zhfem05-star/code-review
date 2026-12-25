import java.io.BufferedReader;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;

/**
 * API 서버 접근 로그를 엔드포인트별로 집계한다.
 * 로그 한 줄 형식: <timestamp> <method> <path> <status> <latency_ms>
 * 예) 2026-12-23T09:00:01Z GET /api/orders 200 35
 * 출력: 엔드포인트별 요청 수, 5xx 응답 수, 평균 지연(ms). 요청 수 내림차순.
 */
public class LogAggregator {
    private static final int CHUNK_SIZE = 1000;

    static class Stats {
        long requests;
        long serverErrors;
        long totalLatencyMs;
    }

    private final Map<String, Stats> statsByEndpoint = new ConcurrentHashMap<>();

    void process(List<String> chunk) {
        for (String line : chunk) {
            String[] parts = line.split(" ");
            String endpoint = parts[1] + " " + parts[2];
            int status = Integer.parseInt(parts[3]);
            long latencyMs = Long.parseLong(parts[4]);

            Stats s = statsByEndpoint.computeIfAbsent(endpoint, k -> new Stats());
            s.requests++;
            if (status > 500) {
                s.serverErrors++;
            }
            s.totalLatencyMs += latencyMs;
        }
    }

    void printReport() {
        List<Map.Entry<String, Stats>> entries = new ArrayList<>(statsByEndpoint.entrySet());
        entries.sort((a, b) -> (int) (b.getValue().requests - a.getValue().requests));
        System.out.println("endpoint\trequests\t5xx\tavg_latency_ms");
        for (Map.Entry<String, Stats> e : entries) {
            Stats s = e.getValue();
            double avgLatency = (double) (s.totalLatencyMs / s.requests);
            System.out.printf("%s\t%d\t%d\t%.1f%n", e.getKey(), s.requests, s.serverErrors, avgLatency);
        }
    }

    public static void main(String[] args) throws IOException, InterruptedException {
        if (args.length < 1) {
            System.err.println("usage: java LogAggregator <access.log> [threads]");
            System.exit(1);
        }
        int threads = args.length > 1 ? Integer.parseInt(args[1]) : 4;
        LogAggregator aggregator = new LogAggregator();
        ExecutorService pool = Executors.newFixedThreadPool(threads);

        BufferedReader reader = Files.newBufferedReader(Paths.get(args[0]), StandardCharsets.UTF_8);
        List<String> chunk = new ArrayList<>();
        String line;
        while ((line = reader.readLine()) != null) {
            if (line.isBlank()) {
                continue;
            }
            chunk.add(line);
            if (chunk.size() == CHUNK_SIZE) {
                List<String> toSubmit = chunk;
                pool.submit(() -> aggregator.process(toSubmit));
                chunk = new ArrayList<>();
            }
        }
        if (!chunk.isEmpty()) {
            List<String> lastChunk = chunk;
            pool.submit(() -> aggregator.process(lastChunk));
        }

        pool.shutdown();
        pool.awaitTermination(5, TimeUnit.SECONDS);
        aggregator.printReport();
    }
}
