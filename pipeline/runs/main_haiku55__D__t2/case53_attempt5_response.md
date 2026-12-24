plexus-io 3.3.0 changed how symlinks that point to directories are scanned, so archiving `symlinks/src` now fails with "Not a directory" on `symDir` and `symLinkToDirOnTheOutside`. I'm reasonably confident the later plexus-io 3.4.0 line includes the follow-up symlink handling, so the smallest fix is to move the dependency to 3.4.0. This still satisfies the rule to stay at the updated version or higher. I could not verify the 3.4.0 changelog or run the build, so this is a best-effort fix.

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
```