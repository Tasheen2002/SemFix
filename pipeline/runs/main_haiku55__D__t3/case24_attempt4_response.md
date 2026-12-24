The failure comes from `slf4j-mock` 2.3.0, which ships an SLF4J 1.x `StaticLoggerBinder`. SLF4J 2.0.4 ignores that binding, so `LoggerFactory` falls back to `NOPLogger` and the tests' cast to `ProxyMock` fails. This is the companion-dependency pattern from the past cases. I'm assuming `slf4j-mock` 2.4.0 is the release that adds an SLF4J 2 provider, but I haven't verified that against its release notes. The fix bumps `slf4j-mock` to 2.4.0 in `dependencyManagement`. The slf4j-api update stays unchanged.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -182,4 +182,4 @@
                 <groupId>org.simplify4u</groupId>
                 <artifactId>slf4j-mock</artifactId>
-                <version>2.3.0</version>
+                <version>2.4.0</version>
             </dependency>
```