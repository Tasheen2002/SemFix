In commons-io 2.9 and later, `FileUtils.copyFile` rejects a directory source with `IllegalArgumentException` ("is not a file") instead of an `IOException`. `copyCustomResources` only catches `FileNotFoundException` and `IOException`, so the exception escapes. The fix catches `IllegalArgumentException` and wraps it in `ValidationException`, which is what the existing test `copyCustomResources_OnDirAsFile_ThrowsIOException` expects. The dependency stays at 2.11.0 and the non-existent-file path still hits the `FileNotFoundException` branch.

```diff
diff --git a/src/main/java/net/masterthought/cucumber/ReportBuilder.java b/src/main/java/net/masterthought/cucumber/ReportBuilder.java
--- a/src/main/java/net/masterthought/cucumber/ReportBuilder.java
+++ b/src/main/java/net/masterthought/cucumber/ReportBuilder.java
@@ -171,8 +171,11 @@
         try {
             FileUtils.copyFile(srcFile, tempFile);
         } catch (FileNotFoundException e) {
             LOG.log(Level.WARNING, "File not found: {0}", srcFile.getAbsolutePath());
             LOG.log(Level.FINE, "", e);
         } catch (IOException e) {
             throw new ValidationException(e);
+        } catch (IllegalArgumentException e) {
+            // commons-io 2.9+ rejects sources that are not regular files (e.g. directories)
+            throw new ValidationException(e);
         }
     }
```