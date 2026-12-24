The 3.3.0 release of plexus-io changed how symlinks that point to directories outside the scanned base directory are handled, which causes the `NotDirectoryException` ("Not a directory: ...symLinkToDirOnTheOutside") in the archiver's file-set scanning. I have not verified the exact upstream change, so this patch is a best guess. It moves plexus-io to the next release, 3.4.0, which is still at or above the required version. If the symlink tests still fail, the fix must instead go in the archiver's handling of symlinked directories.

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