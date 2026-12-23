json-smart 2.4.9 added a nesting-depth guard, so the parser rejects the large, deeply nested instance files in `IssuesTest`. I haven't verified the exact threshold or which release relaxed it. This patch moves to json-smart 2.5.2, which keeps the dependency at or above the updated version and is the likeliest release to have a usable depth policy. If the depth guard still rejects these files, the next step is to configure the parser's depth limit explicitly.

```diff
diff --git a/json/pom.xml b/json/pom.xml
--- a/json/pom.xml
+++ b/json/pom.xml
@@ -29,5 +29,5 @@
             <groupId>net.minidev</groupId>
             <artifactId>json-smart</artifactId>
-            <version>2.4.9</version>
+            <version>2.5.2</version>
         </dependency>
     </dependencies>
```