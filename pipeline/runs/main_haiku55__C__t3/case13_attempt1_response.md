commons-io 2.11.0 added argument checks to `FileUtils.copyFile`. A source that is a directory, or a path that doesn't point to an existing file, now throws `IllegalArgumentException` ("is not a file") instead of `IOException`/`FileNotFoundException`. The fix catches that exception in `copyCustomResources`. A directory source is rethrown as `ValidationException`, as the test expects. A missing file is logged as a warning, as before, so the non-existent-file test still passes.

```diff
diff --git a/src/main/java/net/masterthought/cucumber/ReportBuilder.java b/src/main/java/net/masterthought/cucumber/ReportBuilder.java
--- a/src/main/java/net/masterthought/cucumber/ReportBuilder.java
+++ b/src/main/java/net/masterthought/cucumber/ReportBuilder.java
@@ -173,8 +173,15 @@
         try {
             FileUtils.copyFile(srcFile, tempFile);
         } catch (FileNotFoundException e) {
             LOG.log(Level.WARNING, "File not found: {0}", srcFile.getAbsolutePath());
             LOG.log(Level.FINE, "", e);
+        } catch (IllegalArgumentException e) {
+            // commons-io 2.9+ rejects sources that are not regular files (e.g. directories or missing files)
+            if (srcFile.isDirectory()) {
+                throw new ValidationException(e);
+            }
+            LOG.log(Level.WARNING, "File not found: {0}", srcFile.getAbsolutePath());
+            LOG.log(Level.FINE, "", e);
         } catch (IOException e) {
             throw new ValidationException(e);
         }
```