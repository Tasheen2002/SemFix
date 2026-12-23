The commons-io 2.9+ `FileUtils.copyFile` rejects a source that is not a regular file (such as a directory) with `IllegalArgumentException`, where 2.7 threw `IOException`. `copyCustomResources` only catches `IOException`, so the directory case escapes unwrapped. The fix catches `IllegalArgumentException` and rethrows it as the `ValidationException` the existing contract expects. The missing-file path still goes through `FileNotFoundException`, so its behavior is unchanged.

```diff
diff --git a/src/main/java/net/masterthought/cucumber/ReportBuilder.java b/src/main/java/net/masterthought/cucumber/ReportBuilder.java
--- a/src/main/java/net/masterthought/cucumber/ReportBuilder.java
+++ b/src/main/java/net/masterthought/cucumber/ReportBuilder.java
@@ -172,9 +172,12 @@
 
         try {
             FileUtils.copyFile(srcFile, tempFile);
         } catch (FileNotFoundException e) {
             LOG.log(Level.WARNING, "File not found: {0}", srcFile.getAbsolutePath());
             LOG.log(Level.FINE, "", e);
+        } catch (IllegalArgumentException e) {
+            // commons-io 2.9+ rejects non-file sources (e.g. directories) with IllegalArgumentException
+            throw new ValidationException(new IOException(e.getMessage(), e));
         } catch (IOException e) {
             throw new ValidationException(e);
         }
     }
```