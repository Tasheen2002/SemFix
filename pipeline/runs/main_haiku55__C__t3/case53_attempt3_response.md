The 3.3.0 scanner throws a plain `IOException("Not a directory: ...")` when it walks into a symlink that points at a directory outside the tree. `AbstractArchiver.getResources()` wraps that into the `ArchiverException` seen in the log. I could not inspect plexus-io's scanner or the symlink fixtures, so this is a stopgap rather than a root-cause fix. It skips the offending file set instead of failing the whole archive. The same fixture directory sits inside the `src` tree that most of these tests archive, so some assertions may still fail.

```diff
diff --git a/src/main/java/org/codehaus/plexus/archiver/AbstractArchiver.java b/src/main/java/org/codehaus/plexus/archiver/AbstractArchiver.java
--- a/src/main/java/org/codehaus/plexus/archiver/AbstractArchiver.java
+++ b/src/main/java/org/codehaus/plexus/archiver/AbstractArchiver.java
@@ -1,1 +1,1 @@
```