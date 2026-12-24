The failures come from `plexus-io` 3.3.0 failing with `Not a directory` while scanning `src/test/resources/symlinks`, which contains a symlink to a directory outside the tree. Since the stack traces point at `addDirectory` calls, the scanner in 3.3.0 is apparently descending into that symlink. I could not inspect the `plexus-io` source, so this is an unverified guess: I'm moving to the next `plexus-io` release, 3.4.0, which I believe changed symlink handling. It keeps the dependency at or above the updated version. If 3.4.0 does not resolve it, the root cause needs confirming from the `plexus-io` source.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -55,7 +55,7 @@
     <dependency>
       <groupId>org.codehaus.plexus</groupId>
       <artifactId>plexus-io</artifactId>
-      <version>3.3.0</version>
+      <version>3.4.0</version>
     </dependency>
     <!-- Apache Commons dependencies -->
     <dependency>
```