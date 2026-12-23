In `commons-io` 2.11.0, `FileUtils.copyFile(File, File)` throws `IllegalArgumentException` (instead of `IOException` as in 2.7) when the existing `srcFile` is a directory rather than a regular file. Because `ReportBuilder.copyCustomResources` only caught `FileNotFoundException` and `IOException`, this `IllegalArgumentException` propagated unwrapped instead of being wrapped in `ValidationException` as expected by `ReportBuilderTest`.

Updating `ReportBuilder.copyCustomResources` to also catch `IllegalArgumentException` and wrap it in `ValidationException` preserves the original behavior.

```diff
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