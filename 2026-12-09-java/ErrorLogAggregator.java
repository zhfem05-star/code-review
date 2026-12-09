import java.io.BufferedReader;
import java.io.FileReader;
import java.io.IOException;
import java.nio.file.DirectoryStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;

public class ErrorLogAggregator {

    private static final int THREADS = 4;

    private final Map<String, Integer> errorCounts = new HashMap<>();

    public void processFile(Path file) throws IOException {
        BufferedReader reader = new BufferedReader(new FileReader(file.toFile()));
        String line;
        while ((line = reader.readLine()) != null) {
            String[] parts = line.split(" ");
            String level = parts[2];
            if (!level.equals("ERROR")) {
                continue;
            }
            String service = parts[1];
            errorCounts.put(service, errorCounts.getOrDefault(service, 0) + 1);
        }
        reader.close();
    }

    public void run(Path dir) throws IOException, InterruptedException {
        List<Path> files = new ArrayList<>();
        try (DirectoryStream<Path> stream = Files.newDirectoryStream(dir, "*.log")) {
            for (Path p : stream) {
                files.add(p);
            }
        }
        if (files.isEmpty()) {
            System.out.println("No .log files in " + dir);
            return;
        }

        ExecutorService pool = Executors.newFixedThreadPool(THREADS);
        for (Path file : files) {
            pool.submit(() -> {
                processFile(file);
                return null;
            });
        }
        pool.shutdown();
        pool.awaitTermination(5, TimeUnit.SECONDS);

        printReport();
    }

    private void printReport() {
        List<Map.Entry<String, Integer>> entries = new ArrayList<>(errorCounts.entrySet());
        entries.sort((a, b) -> b.getValue() - a.getValue());
        int total = 0;
        System.out.println("=== ERROR count by service ===");
        for (Map.Entry<String, Integer> e : entries) {
            System.out.printf("%-20s %d%n", e.getKey(), e.getValue());
            total += e.getValue();
        }
        System.out.println("TOTAL: " + total);
    }

    public static void main(String[] args) throws Exception {
        if (args.length != 1) {
            System.err.println("Usage: java ErrorLogAggregator <log-dir>");
            System.exit(1);
        }
        Path dir = Paths.get(args[0]);
        if (!Files.isDirectory(dir)) {
            System.err.println("Not a directory: " + dir);
            System.exit(1);
        }
        new ErrorLogAggregator().run(dir);
    }
}
