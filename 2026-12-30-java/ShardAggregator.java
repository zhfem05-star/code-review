import java.io.BufferedReader;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import java.util.stream.Collectors;
import java.util.stream.Stream;

public class ShardAggregator {

    private static final int THREADS = 4;

    private final Map<String, Long> totals = new HashMap<>();
    private final Map<String, Integer> rowCounts = new ConcurrentHashMap<>();

    public static void main(String[] args) throws Exception {
        if (args.length != 1) {
            System.err.println("usage: java ShardAggregator <shard-dir>");
            System.exit(2);
        }
        ShardAggregator agg = new ShardAggregator();
        agg.run(Paths.get(args[0]));
        agg.printReport();
    }

    void run(Path dir) throws IOException, InterruptedException {
        List<Path> shards;
        try (Stream<Path> stream = Files.list(dir)) {
            shards = stream.filter(p -> p.toString().endsWith(".csv"))
                           .sorted()
                           .collect(Collectors.toList());
        }
        ExecutorService pool = Executors.newFixedThreadPool(THREADS);
        for (Path shard : shards) {
            pool.submit(() -> processShard(shard));
        }
        pool.shutdown();
        pool.awaitTermination(2, TimeUnit.SECONDS);
    }

    void processShard(Path shard) {
        try {
            BufferedReader reader = Files.newBufferedReader(shard);
            String line = reader.readLine(); // header: store_id,amount_cents
            while ((line = reader.readLine()) != null) {
                if (line.isBlank()) {
                    continue;
                }
                String[] parts = line.split(",");
                String store = parts[0].trim();
                long cents = Long.parseLong(parts[1].trim());
                totals.merge(store, cents, Long::sum);
                rowCounts.merge(store, 1, Integer::sum);
            }
        } catch (IOException e) {
            System.err.println("failed to read " + shard + ": " + e.getMessage());
        }
    }

    void printReport() {
        List<String> stores = new ArrayList<>(totals.keySet());
        Collections.sort(stores);
        long grandTotal = 0;
        System.out.println("store\trows\tamount");
        for (String store : stores) {
            long cents = totals.get(store);
            grandTotal += cents;
            System.out.printf("%s\t%d\t%d.%02d%n", store, rowCounts.get(store), cents / 100, cents % 100);
        }
        System.out.printf("TOTAL\t-\t%d.%02d%n", grandTotal / 100, grandTotal % 100);
    }
}
