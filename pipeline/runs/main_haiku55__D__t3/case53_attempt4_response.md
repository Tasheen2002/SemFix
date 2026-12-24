The `Not a directory` errors appear when the archivers walk `src/test/resources/symlinks/src`, which contains symlinks pointing to directories outside the tree. My best guess is that plexus-io 3.3.0 follows those links and throws on the unresolvable targets, where 3.2.0 silently skipped them. I could not confirm this against the plexus-io source, and my previous attempt did not fix the failures. This patch bumps plexus-io to 3.4.0, which I believe contains later symlink-handling changes. That version number is also unverified, so treat this as a low-confidence attempt.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -70,7 +70,7 @@
     <dependency>
       <groupId>org.codehaus.plexus</groupId>
       <artifactId>plexus-io</artifactId>
-      <version>3.3.0</version>
+      <version>3.4.0</version>
     </dependency>
     <!-- Apache Commons dependencies -->
     <dependency>
```