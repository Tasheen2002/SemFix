The failing symlink `src/test/resources/symlinks/src/symLinkToDirOnTheOutside` points to `../dirOnTheOutside/`, which resolves to `src/test/resources/symlinks/dirOnTheOutside`. That target appears to be missing from the repository, so the link is dangling. I believe plexus-io 3.3.0 rejects a link that resolves to no directory with "Not a directory", where 3.2.0 tolerated it. I could not confirm this from the plexus-io source. The patch adds a small file so the target exists as a real directory. The dependency stays at 3.3.0 and no test is changed.

```diff
diff --git a/src/test/resources/symlinks/dirOnTheOutside/README.txt b/src/test/resources/symlinks/dirOnTheOutside/README.txt
new file mode 100644
--- /dev/null
+++ b/src/test/resources/symlinks/dirOnTheOutside/README.txt
@@ -0,0 +1,2 @@
+This directory is the target of the symlink src/symLinkToDirOnTheOutside (../dirOnTheOutside/).
+It must exist as a real directory so the symlink resolves under plexus-io 3.3.0.
```