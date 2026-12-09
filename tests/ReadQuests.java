import dev.ftb.mods.ftblibrary.snbt.SNBT;
import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.nio.file.Files;
import java.nio.file.Path;
import org.apache.maven.artifact.versioning.DefaultArtifactVersion;
import org.apache.maven.artifact.versioning.VersionRange;

/** Run with the pack's own FTB Library and installed NeoForge server classpath. */
class ReadQuests {
    public static void main(String[] args) throws Exception {
        var root = Path.of(args[0]);
        int files = 0;
        try (var paths = Files.walk(root)) {
            for (var path : paths.filter(p -> p.toString().endsWith(".snbt")).toList()) {
                var tag = SNBT.tryRead(path);
                if (tag == null || tag.isEmpty()) throw new IllegalStateException("Empty: " + path);
                files++;
            }
        }
        if (files == 0) throw new IllegalStateException("No quest files: " + root);
        System.out.println("FTB Library parsed " + files + " quest files.");
        int ranges = 0;
        var input = new BufferedReader(new InputStreamReader(System.in));
        for (String line; (line = input.readLine()) != null;) {
            var fields = line.split("\t");
            var range = VersionRange.createFromVersionSpec(fields[2]);
            if (range.hasRestrictions() && !range.containsVersion(new DefaultArtifactVersion(fields[3]))) {
                throw new IllegalStateException(fields[0] + " needs " + fields[1] + " "
                        + fields[2] + ", discovered " + fields[3]);
            }
            if (range.hasRestrictions()) ranges++;
        }
        System.out.println("Matched " + ranges + " declared addon dependency ranges.");
    }
}
