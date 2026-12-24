The symlink `src/test/resources/symlinks/src/symLinkToDirOnTheOutside` points to `../dirOnTheOutside/`, which resolves to `src/test/resources/symlinks/dirOnTheOutside`. That directory is missing from the repository, so the link is dangling. plexus-io 3.2.0 skipped such links silently, while 3.3.0 raises "Not a directory" when it scans the tree. The fix is to add the missing target directory with a placeholder file so the link resolves. I have not verified this against a build.

```diff
diff --git a/src/test/resources/symlinks/dirOnTheOutside/placeholder.txt b/src/test/resources/symlinks/dirOnTheOutside/placeholder.txt
new file mode 100644
--- /dev/null
+++ b/src/test/resources/symlinks/dirOnTheOutside/placeholder.txt
@@ -0,0 +1 @@
+placeholder
```