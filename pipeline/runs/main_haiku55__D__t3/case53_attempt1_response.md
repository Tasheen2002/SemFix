The 3.3.0 scanner appears to mishandle symlinks that point to directories outside the scanned tree, producing `Not a directory` errors. Upgrading `plexus-io` to 3.4.0 should address this. The rules allow a version at or above the updated one, so this keeps the dependency update. I have not verified against the 3.4.0 release notes, so the test run is the real check.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -58,7 +58,7 @@
     <dependency>
       <groupId>org.codehaus.plexus</groupId>
       <artifactId>plexus-io</artifactId>
-      <version>3.3.0</version>
+      <version>3.4.0</version>
     </dependency>
     <!-- Apache Commons dependencies -->
     <dependency>
```