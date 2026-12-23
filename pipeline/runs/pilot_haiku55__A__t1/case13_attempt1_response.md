The failure is in `copyCustomResources`. In commons-io 2.11.0, `FileUtils.copyFile` validates its source with `Validate.isTrue(...)` and throws `IllegalArgumentException` when the source is a directory. In 2.7 it threw an `IOException`, which the existing `catch` mapped to `ValidationException`. The fix is to map that `IllegalArgumentException` to the same `ValidationException`, so the directory-as-file test passes and the non-existent-file path (still `FileNotFoundException`) is unchanged.

```diff
diff --git a/src/main/java/net/masterthought/cucumber/ReportBuilder.java b/src/main/java/net/masterthought/cucumber/ReportBuilder.java
--- a/src/main/java/net/masterthought/cucumber/ReportBuilder.java
+++ b/src/main/java/net/masterthought/cucumber/ReportBuilder.java
@@ -171,6 +171,9 @@
         } catch (FileNotFoundException e) {
             LOG.log(Level.WARNING, "File not found: {0}", srcFile.getAbsolutePath());
             LOG.log(Level.FINE, "", e);
+        } catch (IllegalArgumentException e) {
+            // since commons-io 2.8 invalid source (e.g. a directory) is reported as IllegalArgumentException
+            throw new ValidationException(e);
         } catch (IOException e) {
             throw new ValidationException(e);
         }
```