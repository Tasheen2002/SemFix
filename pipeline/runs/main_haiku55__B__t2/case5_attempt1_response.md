The project's test logging comes from `org.simplify4u:slf4j-mock:2.2.0`, which is an SLF4J 1.x binding (it ships `StaticLoggerBinder`). SLF4J 2.x ignores that binding, so `LoggerFactory` falls back to `NOPLogger`, and the mock's cast to `ProxyMock` fails. The fix is to upgrade `slf4j-mock` to a release built for SLF4J 2. I chose 2.3.0 from memory without checking it, so confirm that version exists and targets SLF4J 2 before relying on it.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -99,7 +99,7 @@
                 <artifactId>mockito-junit-jupiter</artifactId>
                 <version>${mockito.version}</version>
             </dependency>
             <dependency>
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
+                <version>2.3.0</version>
             </dependency>
 
             <!-- dependency coverage -->
```