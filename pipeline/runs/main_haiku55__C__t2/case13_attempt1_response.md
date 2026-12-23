The dependency bump changed `FileUtils.copyFile`. Since commons-io 2.9, it checks its arguments with `requireFile`, which throws `IllegalArgumentException` for a directory or a missing file. Before, it threw `IOException` or `FileNotFoundException`, which the code already handled. The fix is to check the source in `copyCustomResources` first: a directory becomes a `ValidationException` (what the test expects), and a missing file logs the same warning as before and returns.

```diff
diff --git a/src/main/java/net/masterthought/cucumber/ReportBuilder.java b/src/main/java/net/masterthought/cucumber/ReportBuilder.java
--- a/src/main/java/net/masterthought/cucumber/ReportBuilder.java
+++ b/src/main/java/net/masterthought/cucumber/ReportBuilder.java
@@ -170,10 +170,18 @@
     private void copyCustomResources(String resourceLocation, File srcFile) {
         File tempFile = createTempFile(resourceLocation, srcFile.getName());
 
+        // commons-io 2.9+ throws IllegalArgumentException for directories and missing files
+        if (srcFile.isDirectory()) {
+            throw new ValidationException(new IOException("Source '" + srcFile.getAbsolutePath() + "' is a directory"));
+        }
+        if (!srcFile.exists()) {
+            LOG.log(Level.WARNING, "File not found: {0}", srcFile.getAbsolutePath());
+            return;
+        }
+
         try {
             FileUtils.copyFile(srcFile, tempFile);
         } catch (FileNotFoundException e) {
             LOG.log(Level.WARNING, "File not found: {0}", srcFile.getAbsolutePath());
             LOG.log(Level.FINE, "", e);
         } catch (IOException e) {
             throw new ValidationException(e);
         }
     }
```