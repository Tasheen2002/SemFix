The 3.3.0 change most likely altered how plexus-io walks symlinked directories, so the archivers now hit "Not a directory" on `symLinkToDirOnTheOutside`. I'm bumping plexus-io to 3.4.0, which is still at or above the updated version, and leaving the code and tests unchanged. I haven't verified that 3.4.0 fixes this symlink behavior, and I couldn't read `DefaultArchiverManager.java` to rule out the `ROLE` compile error from the last attempt.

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