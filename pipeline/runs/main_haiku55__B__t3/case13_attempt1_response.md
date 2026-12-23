The `commons-io` 2.9+ `FileUtils.copyFile` rejects a directory source with `IllegalArgumentException` ("Parameter 'srcFile' is not a file") instead of the `IOException` that 2.7 threw. `copyCustomResources` only catches `IOException`, so the exception escapes and `ReportBuilderTest` fails. The fix checks for a directory up front and throws the project's `ValidationException`, which is what the test expects. A missing file still goes through the existing `FileNotFoundException` path, so that behavior is unchanged.

```diff
diff --git a/src/main/java/net/masterthought/cucumber/ReportBuilder.java b/src/main/java/net/masterthought/cucumber/ReportBuilder.java
--- a/src/main/java/net/masterthought/cucumber/ReportBuilder.java
+++ b/src/main/java/net/masterthought/cucumber/ReportBuilder.java
@@ -172,6 +172,10 @@ public class ReportBuilder {
     private void copyCustomResources(String resourceLocation, File srcFile) {
         File tempFile = createTempFile(resourceLocation, srcFile.getName());
 
+        if (srcFile.isDirectory()) {
+            throw new ValidationException("Custom resource is a directory: " + srcFile.getAbsolutePath());
+        }
+
         try {
             FileUtils.copyFile(srcFile, tempFile);
         } catch (FileNotFoundException e) {
```