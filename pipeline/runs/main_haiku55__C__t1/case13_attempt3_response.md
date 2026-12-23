The 2.11.0 `FileUtils.copyFile` validates its source with `requireFile`, which throws `IllegalArgumentException` ("is not a file") for a directory. Version 2.7 raised an `IOException` instead. `copyCustomResources` only catches `FileNotFoundException` and `IOException`, so the new exception escapes. The fix rejects directories explicitly and throws the existing `ValidationException`, which is what the test expects. Missing files still go through `copyFile` and still get the warning path.

```diff
diff --git a/src/main/java/net/masterthought/cucumber/ReportBuilder.java b/src/main/java/net/masterthought/cucumber/ReportBuilder.java
--- a/src/main/java/net/masterthought/cucumber/ReportBuilder.java
+++ b/src/main/java/net/masterthought/cucumber/ReportBuilder.java
@@ -169,4 +169,8 @@
     private void copyCustomResources(String resourceLocation, File srcFile) {
+        if (srcFile.isDirectory()) {
+            throw new ValidationException(new IOException("Source '" + srcFile.getAbsolutePath() + "' is a directory"));
+        }
+
         File tempFile = createTempFile(resourceLocation, srcFile.getName());
 
         try {
```