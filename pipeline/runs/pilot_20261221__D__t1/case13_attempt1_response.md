In `commons-io` 2.11.0, `FileUtils.copyFile(File, File)` validates that the source is a regular file and throws `IllegalArgumentException` (instead of `IOException` as in 2.7) when passed a directory. Catching `IllegalArgumentException` alongside `IOException` in `ReportBuilder.copyCustomResources` restores the expected behavior of wrapping the failure in a `ValidationException`.

```diff
diff --git a/src/main/java/net/masterthought/cucumber/ReportBuilder.java b/src/main/java/net/masterthought/cucumber/ReportBuilder.java
--- a/src/main/java/net/masterthought/cucumber/ReportBuilder.java
+++ b/src/main/java/net/masterthought/cucumber/ReportBuilder.java
@@ -175,7 +175,7 @@
         } catch (FileNotFoundException e) {
             LOG.log(Level.WARNING, "File not found: {0}", srcFile.getAbsolutePath());
             LOG.log(Level.FINE, "", e);
-        } catch (IOException e) {
+        } catch (IOException | IllegalArgumentException e) {
             throw new ValidationException(e);
         }
     }
```