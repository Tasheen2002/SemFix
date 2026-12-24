plexus-io 3.3.0 fails when it scans a directory that contains a dangling directory symlink. The fixture `src/test/resources/symlinks/src/symLinkToDirOnTheOutside` points to `../dirOnTheOutside/`, which does not exist, so the scan reports "Not a directory". Adding that target directory, with a placeholder file so git tracks it, makes the symlink valid again. The fixture stays in place and the tests are not changed. I have not run the build, so this rests on the error pattern rather than a confirmed plexus-io source change.

```diff
diff --git a/src/test/resources/symlinks/dirOnTheOutside/placeholder.txt b/src/test/resources/symlinks/dirOnTheOutside/placeholder.txt
new file mode 100644
--- /dev/null
+++ b/src/test/resources/symlinks/dirOnTheOutside/placeholder.txt
@@ -0,0 +1 @@
+placeholder
```