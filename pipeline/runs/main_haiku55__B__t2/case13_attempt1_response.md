commons-io 2.11.0 validates its arguments more strictly than 2.7. `FileUtils.copyFile` now throws `IllegalArgumentException` ("is not a file") when the source is a directory, where 2.7 threw an `IOException`. `copyCustomResources` only catches `FileNotFoundException` and `IOException`, so the new exception escapes and the test expecting a `ValidationException` fails. The fix is to check for a directory before copying and throw the same `ValidationException` the code and test already expect. The non-existent-file path still goes through the existing `FileNotFoundException` handling.

```diff
diff --git a/src/main/java/net/masterthought/cucumber/ReportBuilder.java b/src/main/java/net/masterthought/cucumber/ReportBuilder.java
--- a/src/main/java/net/masterthought/cucumber/ReportBuilder.java
+++ b/src/main/java/net/masterthought/cucumber/ReportBuilder.java
@@ -168,6 +168,11 @@
     private void copyCustomResources(String resourceLocation, File srcFile) {
+        if (srcFile.isDirectory()) {
+            throw new ValidationException(String.format("Source '%s' is a directory, not a file",
+                    srcFile.getAbsolutePath()), new IOException("Source is a directory"));
+        }
         File tempFile = createTempFile(resourceLocation, srcFile.getName());
 
         try {
             FileUtils.copyFile(srcFile, tempFile);
```