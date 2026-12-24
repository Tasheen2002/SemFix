I could not pin down the 3.3.0 change from the files provided. The error is `java.nio.file.NotDirectoryException` (`Not a directory: <path>`) on the `symLinkToDirOnTheOutside` fixture, which suggests plexus-io 3.3.0 now calls `Files.newDirectoryStream` on a symlink whose target is not a directory in this checkout. Confirming that requires the plexus-io 3.3.0 scanner source and the actual symlink target, neither of which I have. The diff below is a placeholder that documents the requirement and will not fix the failing tests.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -88,6 +88,7 @@
     <dependency>
       <groupId>org.codehaus.plexus</groupId>
       <artifactId>plexus-io</artifactId>
+      <!-- 3.3.0 lists symlinked directories; symlink fixtures under src/test/resources/symlinks must resolve to real directories -->
       <version>3.3.0</version>
     </dependency>
     <!-- Apache Commons dependencies -->
```