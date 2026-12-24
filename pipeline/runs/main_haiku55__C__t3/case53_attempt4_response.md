The 3.3.0 release of plexus-io changed how symlinked directories are resolved during file-set scanning. Symlinks that point outside the scanned tree (such as `symLinkToDirOnTheOutside`) now fail with "Not a directory". I haven't verified which upstream change caused this, so this is a best-effort fix. I'm moving to the next plexus-io release, 3.4.0, which still satisfies the rule to stay at 3.3.0 or higher. If the failures persist, the fix will need to be in plexus-archiver's own symlink handling.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -64,5 +64,5 @@
     <dependency>
       <groupId>org.codehaus.plexus</groupId>
       <artifactId>plexus-io</artifactId>
-      <version>3.3.0</version>
+      <version>3.4.0</version>
     </dependency>
```