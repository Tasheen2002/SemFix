In `commons-io` 2.11.0, `FileUtils.copyFile(File, File)` validates `srcFile` with `requireFile`, throwing `IllegalArgumentException` instead of `IOException` when `srcFile` exists and is a directory. Catching `IllegalArgumentException` alongside `IOException` in `ReportBuilder.copyCustomResources` wraps it in `ValidationException` as before while keeping `FileNotFoundException` handling unchanged.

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