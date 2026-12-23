The 2.11.0 `FileUtils.copyFile` validates its source with `requireFile`, which throws `IllegalArgumentException` for directories and missing files. Version 2.7 threw `IOException` (directory) or `FileNotFoundException` (missing), which the existing `catch` blocks handled. The fix checks for those two cases explicitly and throws the same exception types as before, so the existing `ValidationException` and "file not found" warning behavior is preserved.

```diff
diff --git a/src/main/java/net/masterthought/cucumber/ReportBuilder.java b/src/main/java/net/masterthought/cucumber/ReportBuilder.java
--- a/src/main/java/net/masterthought/cucumber/ReportBuilder.java
+++ b/src/main/java/net/masterthought/cucumber/ReportBuilder.java
@@ -127,7 +127,13 @@
     private void copyCustomResources(String resourceLocation, File srcFile) {
         File tempFile = createTempFile(resourceLocation, srcFile.getName());
 
         try {
+            if (!srcFile.exists()) {
+                throw new FileNotFoundException(srcFile.getAbsolutePath());
+            }
+            if (srcFile.isDirectory()) {
+                throw new IOException("Source '" + srcFile.getAbsolutePath() + "' is a directory");
+            }
             FileUtils.copyFile(srcFile, tempFile);
         } catch (FileNotFoundException e) {
             LOG.log(Level.WARNING, "File not found: {0}", srcFile.getAbsolutePath());
             LOG.log(Level.FINE, "", e);
         } catch (IOException e) {
             throw new ValidationException(e);
         }
     }
```