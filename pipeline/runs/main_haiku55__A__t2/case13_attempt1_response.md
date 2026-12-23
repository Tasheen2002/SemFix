The 2.11.0 release of commons-io validates its inputs more strictly. `FileUtils.copyFile` now throws `IllegalArgumentException` ("Parameter 'srcFile' is not a file") when the source is a directory, where 2.7 threw an `IOException`. The existing code only catches `FileNotFoundException` and `IOException`, so the exception escapes. The fix is to handle a missing source explicitly (keeping the old warn-and-skip behavior) and to translate the `IllegalArgumentException` into the `ValidationException` the directory test expects.

```diff
diff --git a/src/main/java/net/masterthought/cucumber/ReportBuilder.java b/src/main/java/net/masterthought/cucumber/ReportBuilder.java
--- a/src/main/java/net/masterthought/cucumber/ReportBuilder.java
+++ b/src/main/java/net/masterthought/cucumber/ReportBuilder.java
@@ -171,10 +171,18 @@
         File tempFile = createTempFile(resourceLocation, srcFile.getName());
 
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
+        } catch (IllegalArgumentException e) {
+            // commons-io 2.9+ rejects directories and other non-regular files with IllegalArgumentException
+            throw new ValidationException(String.format("Custom resource is not a file: %s", srcFile.getAbsolutePath()), e);
         } catch (IOException e) {
             throw new ValidationException(e);
         }
```