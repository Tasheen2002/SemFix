The failure comes from `copyCustomResources`. The test passes the directory `src/test/resources/js` as a custom file. In commons-io 2.11.0, `FileUtils.copyFile` validates its source with `requireFile`, which throws `IllegalArgumentException` for a directory. Version 2.7 threw an `IOException` instead, which the code wrapped in `ValidationException`. The fix validates the source explicitly before copying, so a directory still raises `ValidationException` and a missing file is still logged and skipped. The dependency stays at 2.11.0.

```diff
diff --git a/src/main/java/net/masterthought/cucumber/ReportBuilder.java b/src/main/java/net/masterthought/cucumber/ReportBuilder.java
--- a/src/main/java/net/masterthought/cucumber/ReportBuilder.java
+++ b/src/main/java/net/masterthought/cucumber/ReportBuilder.java
@@ -170,6 +170,16 @@
     private void copyCustomResources(String resourceLocation, File srcFile) {
         File tempFile = createTempFile(resourceLocation, srcFile.getName());
 
+        // commons-io 2.9+ rejects directories with IllegalArgumentException instead of IOException
+        if (srcFile.isDirectory()) {
+            throw new ValidationException(new IOException("Custom resource is a directory: " + srcFile.getAbsolutePath()));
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