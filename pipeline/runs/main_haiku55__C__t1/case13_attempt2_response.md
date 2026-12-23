In commons-io 2.11.0, `FileUtils.copyFile` validates its source with `Validate.isTrue(srcFile.isFile())`, which throws `IllegalArgumentException` for directories and missing files. Version 2.7 threw `IOException`/`FileNotFoundException` instead. The fix is to check the source explicitly in `copyCustomResources` and throw the same exceptions as before, so a directory raises `ValidationException` and a missing file logs a warning.

```diff
diff --git a/src/main/java/net/masterthought/cucumber/ReportBuilder.java b/src/main/java/net/masterthought/cucumber/ReportBuilder.java
--- a/src/main/java/net/masterthought/cucumber/ReportBuilder.java
+++ b/src/main/java/net/masterthought/cucumber/ReportBuilder.java
@@ -171,8 +171,14 @@
 private void copyCustomResources(String resourceLocation, File srcFile) {
         File tempFile = createTempFile(resourceLocation, srcFile.getName());
 
         try {
+            if (srcFile.isDirectory()) {
+                throw new IOException("Source '" + srcFile + "' exists but is a directory");
+            }
+            if (!srcFile.exists()) {
+                throw new FileNotFoundException("Source '" + srcFile + "' does not exist");
+            }
             FileUtils.copyFile(srcFile, tempFile);
         } catch (FileNotFoundException e) {
             LOG.log(Level.WARNING, "File not found: {0}", srcFile.getAbsolutePath());
             LOG.log(Level.FINE, "", e);
```