import java.io.BufferedReader;
import java.io.FileReader;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import java.util.stream.Collectors;
import java.util.stream.Stream;

/**
 * 여러 액세스 로그 파일을 병렬로 읽어 상태 코드별 요청 수와 5xx 비율을 집계한다.
 * 로그 한 줄 형식: <timestamp> <method> <path> <status> <latencyMs>
 * 사용법: java LogStatusAggregator <log-dir> [threads]
 */
public class LogStatusAggregator {

    private final Map<Integer, Integer> statusCounts = new HashMap<>();
    private final ExecutorService pool;

    public LogStatusAggregator(int threads) {
        this.pool = Executors.newFixedThreadPool(threads);
    }

    public void aggregate(List<Path> files) throws InterruptedException {
        for (Path file : files) {
            pool.submit(() -> processFile(file));
        }
        pool.shutdown();
        pool.awaitTermination(5, TimeUnit.SECONDS);
    }

    private void processFile(Path file) {
        try {
            BufferedReader reader = new BufferedReader(new FileReader(file.toFile()));
            String line;
            while ((line = reader.readLine()) != null) {
                if (line.isBlank() || line.startsWith("#")) {
                    continue;
                }
                String[] fields = line.trim().split("\\s+");
                int status = Integer.parseInt(fields[3]);
                statusCounts.merge(status, 1, Integer::sum);
            }
        } catch (IOException e) {
            System.err.println("failed to read " + file + ": " + e.getMessage());
        }
    }

    public Map<Integer, Integer> getStatusCounts() {
        return new TreeMap<>(statusCounts);
    }

    public static int totalRequests(Map<Integer, Integer> counts) {
        return counts.values().stream().mapToInt(Integer::intValue).sum();
    }

    public static double serverErrorRate(Map<Integer, Integer> counts) {
        int total = totalRequests(counts);
        if (total == 0) {
            return 0.0;
        }
        int errors = counts.entrySet().stream()
                .filter(e -> e.getKey() >= 500)
                .mapToInt(Map.Entry::getValue)
                .sum();
        return errors / total * 100;
    }

    public static void main(String[] args) throws IOException, InterruptedException {
        if (args.length < 1) {
            System.err.println("usage: java LogStatusAggregator <log-dir> [threads]");
            System.exit(1);
        }
        Path dir = Paths.get(args[0]);
        int threads = args.length > 1 ? Integer.parseInt(args[1]) : 4;

        List<Path> files;
        try (Stream<Path> s = Files.list(dir)) {
            files = s.filter(p -> p.toString().endsWith(".log"))
                     .sorted()
                     .collect(Collectors.toList());
        }

        LogStatusAggregator agg = new LogStatusAggregator(threads);
        agg.aggregate(files);

        Map<Integer, Integer> counts = agg.getStatusCounts();
        counts.forEach((status, n) -> System.out.printf("%d\t%d%n", status, n));
        System.out.printf("total\t%d%n", totalRequests(counts));
        System.out.printf("5xx_rate\t%.2f%%%n", serverErrorRate(counts));
    }
}
