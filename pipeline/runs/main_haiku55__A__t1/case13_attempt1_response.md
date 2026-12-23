The dependency update changed how `FileUtils.copyFile` rejects bad sources. In commons-io 2.9+, passing a directory throws `IllegalArgumentException` ("Parameter 'srcFile' is not a file") where 2.7 threw an `IOException`. `copyCustomResources` only catches `FileNotFoundException` and `IOException`, so the new exception escapes and breaks `copyCustomResources_OnDirAsFile_ThrowsIOException`, which expects a `ValidationException`. The fix wraps that exception the same way the existing `IOException` branch does. Missing files still hit the `FileNotFoundException` branch and are only logged, so the invalid-path test is unaffected.

```diff
diff --git a/src/main/java/net/masterthought/cucumber/ReportBuilder.java b/src/main/java/net/masterthought/cucumber/ReportBuilder.java
--- a/src/main/java/net/masterthought/cucumber/ReportBuilder.java
+++ b/src/main/java/net/masterthought/cucumber/ReportBuilder.java
@@ -163,6 +163,8 @@
             LOG.log(Level.FINE, "", e);
         } catch (IOException e) {
             throw new ValidationException(e);
+        } catch (IllegalArgumentException e) {
+            // commons-io 2.9+ reports a directory (not a file) as IllegalArgumentException instead of IOException
+            throw new ValidationException(new IOException(e.getMessage(), e));
         }
     }
 
```