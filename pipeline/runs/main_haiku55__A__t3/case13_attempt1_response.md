Commons-io 2.9+ validates the source in `FileUtils.copyFile` and throws `IllegalArgumentException` for a directory, where 2.7 threw `IOException`. The test `copyCustomResources_OnDirAsFile_ThrowsIOException` expects a `ValidationException`, so the call fails with the wrong exception type. The fix checks for a directory before copying and throws `ValidationException`, as before. It also checks for a missing file up front and logs the same warning, so the non-existent-file path keeps its previous behavior. The dependency stays at 2.11.0.

```diff
diff --git a/src/main/java/net/masterthought/cucumber/ReportBuilder.java b/src/main/java/net/masterthought/cucumber/ReportBuilder.java
--- a/src/main/java/net/masterthought/cucumber/ReportBuilder.java
+++ b/src/main/java/net/masterthought/cucumber/ReportBuilder.java
@@ -168,6 +168,15 @@
     private void copyCustomResources(String resourceLocation, File srcFile) {
         File tempFile = createTempFile(resourceLocation, srcFile.getName());
 
+        if (srcFile.isDirectory()) {
+            throw new ValidationException(new IOException("Source is a directory: " + srcFile.getAbsolutePath()));
+        }
+        if (!srcFile.exists()) {
+            LOG.log(Level.WARNING, "File not found: {0}", srcFile.getAbsolutePath());
+            return;
+        }
+
         try {
             FileUtils.copyFile(srcFile, tempFile);
         } catch (FileNotFoundException e) {
```