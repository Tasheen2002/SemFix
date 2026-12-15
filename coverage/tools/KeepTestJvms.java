// Keeps only the JaCoCo sessions (one per JVM) that ran at least one project class, i.e. the test JVMs.
// Maven's own JVM also gets the agent and loads libraries such as SLF4J; without this it would count as "run by tests".
// Args: in.exec out.exec prefix1:prefix2 (package prefixes with slashes). Prints one line per session.
import java.io.*;
import java.util.*;
import org.jacoco.cli.internal.core.data.*;

public class KeepTestJvms {
    static List<ExecutionData> data = new ArrayList<ExecutionData>();
    static SessionInfo session;
    static ExecutionDataWriter out;
    static String[] prefixes;

    static void flush() {
        if (session == null) return;
        int project = 0;
        for (ExecutionData d : data)
            for (String p : prefixes)
                if (d.getName().startsWith(p)) { project++; break; }
        System.out.println("JVM_SESSION project_classes=" + project + " all_classes=" + data.size() + (project > 0 ? " KEPT" : " DROPPED"));
        if (project > 0) {
            out.visitSessionInfo(session);
            for (ExecutionData d : data) out.visitClassExecution(d);
        }
        data.clear();
    }

    public static void main(String[] a) throws Exception {
        prefixes = a[2].split(":");
        OutputStream os = new BufferedOutputStream(new FileOutputStream(a[1]));
        out = new ExecutionDataWriter(os);
        ExecutionDataReader r = new ExecutionDataReader(new BufferedInputStream(new FileInputStream(a[0])));
        r.setSessionInfoVisitor(new ISessionInfoVisitor() {
            public void visitSessionInfo(SessionInfo s) { flush(); session = s; }
        });
        r.setExecutionDataVisitor(new IExecutionDataVisitor() {
            public void visitClassExecution(ExecutionData d) { data.add(d); }
        });
        r.read();
        flush();
        os.close();
    }
}
