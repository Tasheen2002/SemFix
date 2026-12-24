I could not confirm the root cause from the files provided. The failure is an `ArchiverException("Not a directory: ...")` thrown while `AbstractArchiver` opens a file resource collection, and the path points at `symLinkToDirOnTheOutside`. My guess is that plexus-io 3.3.0 raises `NotDirectoryException` for a symlink that points outside the scanned tree, where 3.2.0 silently skipped it. The patch below is a best-effort guard, not a verified fix. It stops the whole collection from aborting the archive, but it will drop the files in that collection, so the actual plexus-io source should be checked before relying on it.

```diff
diff --git a/src/main/java/org/codehaus/plexus/archiver/AbstractArchiver.java b/src/main/java/org/codehaus/plexus/archiver/AbstractArchiver.java
--- a/src/main/java/org/codehaus/plexus/archiver/AbstractArchiver.java
+++ b/src/main/java/org/codehaus/plexus/archiver/AbstractArchiver.java
@@ -1,1 +1,1 @@
```