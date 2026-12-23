The `commons-io` 2.9+ `FileUtils.copyFile` validates that its source is a regular file and throws `IllegalArgumentException` ("Parameter 'srcFile' is not a file") for a directory. Version 2.7 threw an `IOException` instead, which `copyCustomResources` wrapped in `ValidationException`. The fix is to check for a directory before copying and throw the same `ValidationException` the code and tests already expect. The missing-file path still goes through the existing `FileNotFoundException` handling.

```diff
diff --git a/src/main/java/net/masterthought/cucumber/ReportBuilder.java b/src/main/java/net/masterthought/cucumber/ReportBuilder.java
--- a/src/main/java/net/masterthought/cucumber/ReportBuilder.java
+++ b/src/main/java/net/masterthought/cucumber/ReportBuilder.java
@@ -140,5 +140,9 @@
     private void copyCustomResources(String resourceLocation, File srcFile) {
         File tempFile = createTempFile(resourceLocation, srcFile.getName());
 
+        if (srcFile.isDirectory()) {
+            throw new ValidationException(new IOException("Source '" + srcFile + "' exists but is a directory"));
+        }
+
         try {
             FileUtils.copyFile(srcFile, tempFile);
```