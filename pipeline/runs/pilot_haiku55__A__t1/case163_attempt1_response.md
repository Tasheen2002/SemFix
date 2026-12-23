The 2.4.9 release added a nesting-depth guard to the JSON parser, so the existing test payloads (large, deeply nested instance files parsed by `JSONObjectConverter` via `JSON.readInstance`) now get rejected. I could not confirm the exact depth rule or a parser flag to relax it, so I'm moving `json-smart` to a later release, 2.5.2, which still satisfies the "new version or higher" rule. This fix is unverified: if 2.5.2 keeps the same guard, the tests will still fail and a parser-level change would be needed.

```diff
diff --git a/json/pom.xml b/json/pom.xml
--- a/json/pom.xml
+++ b/json/pom.xml
@@ -22,7 +22,7 @@
         <dependency>
             <groupId>net.minidev</groupId>
             <artifactId>json-smart</artifactId>
-            <version>2.4.9</version>
+            <version>2.5.2</version>
         </dependency>
     </dependencies>
 
```