The failures come from plexus-io 3.3.0 changing how it walks symlinked directories. With `followingSymLinks` off, it now fails on `symLinkToDirOnTheOutside` (`Not a directory`) across the archiver tests. I'm bumping plexus-io to 3.4.0, a higher version that keeps the updated dependency, in the hope that it corrects this symlink handling. I could not inspect the plexus-io source, so this is an unverified fix.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -64,5 +64,5 @@
       <groupId>org.codehaus.plexus</groupId>
       <artifactId>plexus-io</artifactId>
-      <version>3.3.0</version>
+      <version>3.4.0</version>
     </dependency>
     <!-- Apache Commons dependencies -->
```