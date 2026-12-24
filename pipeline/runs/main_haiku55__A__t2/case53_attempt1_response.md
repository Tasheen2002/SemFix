The visible code doesn't show where plexus-io 3.3.0 now resolves `symLinkToDirOnTheOutside`, so I can't confirm the cause. My best guess is that 3.3.0 follows directory symlinks that point outside the scanned tree and fails with "Not a directory" when the target can't be resolved as a directory. The stack frames point at the `addDirectory(src)` calls, which walk the symlink fixture.

The diff below is a low-confidence attempt: it bumps the companion `plexus-utils` to 3.5.1 on the theory that it carries the matching file-system handling. It may not fix the failures, and it could affect other tests. Verifying it needs the plexus-io 3.3.0 source or the symlink fixture's target.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -52,7 +52,7 @@
     <dependency>
       <groupId>org.codehaus.plexus</groupId>
       <artifactId>plexus-utils</artifactId>
-      <version>3.4.1</version>
+      <version>3.5.1</version>
     </dependency>
     <dependency>
       <groupId>org.codehaus.plexus</groupId>
```