commons-io 2.9 and later validate the source with `requireFile`, which throws `IllegalArgumentException("Parameter 'srcFile' is not a file: ...")` when given a directory. Version 2.7 threw an `IOException` instead. `copyCustomResources` only catches `IOException`, so the directory case now escapes as an unchecked exception rather than the `ValidationException` the test expects. The fix is to reject directories explicitly before calling `FileUtils.copyFile`, and wrap the failure in the same `ValidationException` as before. Non-existent files still take the existing warning path.

```diff
diff --git a/src/main/java/net/masterthought/cucumber/ReportBuilder.java b/src/main/java/net/masterthought/cucumber/ReportBuilder.java
--- a/src/main/java/net/masterthought/cucumber/ReportBuilder.java
+++ b/src/main/java/net/masterthought/cucumber/ReportBuilder.java
@@ -171,6 +171,10 @@
     private void copyCustomResources(String resourceLocation, File srcFile) {
         File tempFile = createTempFile(resourceLocation, srcFile.getName());
 
+        // commons-io >= 2.9 throws IllegalArgumentException for directories instead of IOException
+        if (srcFile.isDirectory()) {
+            throw new ValidationException(new IOException("Source '" + srcFile + "' exists but is a directory"));
+        }
+
         try {
             FileUtils.copyFile(srcFile, tempFile);
         } catch (FileNotFoundException e) {
```