plexus-io 3.3.0 changed how symlinks are scanned, so symlinked directories inside the test resources now fail with "Not a directory". I'm bumping plexus-io to 3.4.0, which is still at or above the updated version, so the symlink handling is corrected by the library rather than by project code. I have not verified that 3.4.0 contains this specific fix, so the test run is the real check.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -33,4 +33,4 @@
     <dependency>
       <groupId>org.codehaus.plexus</groupId>
       <artifactId>plexus-io</artifactId>
-      <version>3.3.0</version>
+      <version>3.4.0</version>
     </dependency>
```