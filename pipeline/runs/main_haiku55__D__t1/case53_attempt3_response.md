The symlink `src/test/resources/symlinks/src/symLinkToDirOnTheOutside` points to `../dirOnTheOutside/`, which resolves to `src/test/resources/symlinks/dirOnTheOutside`. That directory is not in the repository, so the link dangles. plexus-io 3.2.0 archived dangling symlinks without complaint, but 3.3.0 checks the link target as a directory and fails with "Not a directory". Git does not track empty directories, so I'm adding a tracked file inside the target directory so the symlink resolves to a real directory again. I haven't been able to confirm the `symDir` case from the excerpt, so this fix is inferred from the symlink target rather than verified against the test run.

```diff
diff --git a/src/test/resources/symlinks/dirOnTheOutside/fileOnTheOutside.txt b/src/test/resources/symlinks/dirOnTheOutside/fileOnTheOutside.txt
new file mode 100644
--- /dev/null
+++ b/src/test/resources/symlinks/dirOnTheOutside/fileOnTheOutside.txt
@@ -0,0 +1 @@
+This file lives in the directory that symLinkToDirOnTheOutside points to.
```