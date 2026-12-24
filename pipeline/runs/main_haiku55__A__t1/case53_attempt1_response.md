The 3.3.0 release of plexus-io starts failing on the `symLinkToDirOnTheOutside` fixture. It scans symlinked directories that point outside the base directory and throws `Not a directory` instead of skipping or storing them as links. I can't see the plexus-io source to confirm the exact mechanism, so this patch bumps plexus-io to a later release, 3.4.0, which I expect contains the fix. Treat it as a best guess: if 3.4.0 doesn't resolve the failures, the next step is to inspect the plexus-io 3.3.0 scanner code.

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
       <groupId>commons-io</groupId>
```