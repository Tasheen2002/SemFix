plexus-io 3.3.0 stops silently skipping directory symlinks whose targets are missing. It now tries to open them as directories and throws `NotDirectoryException` ("Not a directory: ..."). The fixture `src/test/resources/symlinks/src/symLinkToDirOnTheOutside` points to `../dirOnTheOutside/`, which doesn't exist in the repository, so every test that archives `src/` fails. The fix is to restore the missing target directory so the fixture symlink resolves again. I haven't run the build, so this rests on that diagnosis.

```diff
diff --git a/src/test/resources/symlinks/dirOnTheOutside/README.txt b/src/test/resources/symlinks/dirOnTheOutside/README.txt
new file mode 100644
--- /dev/null
+++ b/src/test/resources/symlinks/dirOnTheOutside/README.txt
@@ -0,0 +1 @@
+Target directory for the symlink src/symLinkToDirOnTheOutside (../dirOnTheOutside/).
```