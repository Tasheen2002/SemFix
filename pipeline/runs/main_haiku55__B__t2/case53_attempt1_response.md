plexus-io 3.3.0 changed how symlinks are handled during directory scanning. Several tests now fail with `Not a directory` on `symLinkToDirOnTheOutside`, which is a symlink pointing outside the scanned tree. I can't see the plexus-io source here, so I haven't confirmed the exact root cause. The fix assumes plexus-io 3.4.0 corrects this symlink handling. It stays within the allowed "new version or higher" rule. If the tests still fail on 3.4.0, the next step is to inspect the plexus-io symlink code path.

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
   </dependencies>
```