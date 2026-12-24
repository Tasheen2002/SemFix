The 3.3.0 release of plexus-io changed how it scans symlinks. The `src` tree used by these tests contains `symLinkToDirOnTheOutside`, and the scan now fails with "Not a directory" when it reaches that link. I can't see the plexus-io internals from this repo, so the fix is to move to the next plexus-io release, 3.4.0, which is at or above the required version. I haven't verified that 3.4.0 resolves this specific symlink failure, so the test run is the real check.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -65,4 +65,4 @@
       <groupId>org.codehaus.plexus</groupId>
       <artifactId>plexus-io</artifactId>
-      <version>3.3.0</version>
+      <version>3.4.0</version>
     </dependency>
```