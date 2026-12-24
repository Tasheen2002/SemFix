The 3.3.0 scanner appears to reject symlinks whose targets are not regular directories under the scanned tree (the symlinks are relative, e.g. `../dirOnTheOutside/`). I could not inspect the plexus-io 3.3.0 source, so this fix is a guess. It gives the outside-directory symlink a real target so the link is no longer dangling. It does not address `symDir`, which also fails, so the patch may not make the tests pass.

```diff
diff --git a/src/test/resources/symlinks/dirOnTheOutside/.gitkeep b/src/test/resources/symlinks/dirOnTheOutside/.gitkeep
new file mode 100644
--- /dev/null
+++ b/src/test/resources/symlinks/dirOnTheOutside/.gitkeep
@@ -0,0 +1 @@
+
```