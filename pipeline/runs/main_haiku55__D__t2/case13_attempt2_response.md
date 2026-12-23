The dependency bump to commons-io 2.11.0 changed `FileUtils.copyFile`. It now validates its source with `requireFile`, which throws `IllegalArgumentException` for a directory or missing file. Before, it threw `IOException` or `FileNotFoundException`, which `ReportBuilder.copyCustomResources` already handled. The fix keeps the old behavior in `ReportBuilder` by checking the source before copying: a missing file logs a warning and is skipped, and a directory raises `ValidationException`.

```diff
diff --git a/src/main/java/net/masterthought/cucumber/ReportBuilder.java b/src/main/java/net/masterthought/cucumber/ReportBuilder.java
--- a/src/main/java/net/masterthought/cucumber/ReportBuilder.java
+++ b/src/main/java/net/masterthought/cucumber/ReportBuilder.java
@@ -170,5 +170,14 @@
     private void copyCustomResources(String resourceLocation, File srcFile) {
         File tempFile = createTempFile(resourceLocation, srcFile.getName());
 
+        // commons-io 2.9+ throws IllegalArgumentException for non-files; keep the previous behaviour
+        if (!srcFile.exists()) {
+            LOG.log(Level.WARNING, "File not found: {0}", srcFile.getAbsolutePath());
+            return;
+        }
+        if (srcFile.isDirectory()) {
+            throw new ValidationException(new IOException("Source '" + srcFile + "' is a directory"));
+        }
+
         try {
             FileUtils.copyFile(srcFile, tempFile);
```