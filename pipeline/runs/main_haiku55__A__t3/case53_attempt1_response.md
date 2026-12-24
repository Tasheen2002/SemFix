I could not confirm the root cause from the files provided. The failure is `Not a directory` on `symLinkToDirOnTheOutside`, which suggests plexus-io 3.3.0 now tries to open a symlink that resolves to a non-directory, probably because its target lies outside the fixture tree. I could not inspect plexus-io's source or the fixture symlink's target, so the fix below is an unverified guess: moving to a later plexus-io release (3.4.0) that may have reworked symlink handling. If the build still fails, the fixture symlink target is the next place to look.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -65,5 +65,5 @@
       <groupId>org.codehaus.plexus</groupId>
       <artifactId>plexus-io</artifactId>
-      <version>3.3.0</version>
+      <version>3.4.0</version>
     </dependency>
     <!-- Apache Commons dependencies -->
```