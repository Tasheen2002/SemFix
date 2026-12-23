The failure comes from commons-io 2.11.0, which changed `FileUtils.copyFile` on a directory. The old 2.7 code threw an `IOException`, which `copyCustomResources` wrapped in `ValidationException`. The 2.11.0 code throws an unchecked `IllegalArgumentException` ("Parameter 'srcFile' is not a file") instead, so it escapes the existing handler. The fix is to wrap that exception in `ValidationException` as well, which keeps the existing contract that a directory passed as a custom resource fails with `ValidationException`. I haven't compiled or run the tests, and I'm assuming `ValidationException` has a `Throwable` constructor, which the existing `new ValidationException(e)` calls suggest.

```diff
diff --git a/src/main/java/net/masterthought/cucumber/ReportBuilder.java b/src/main/java/net/masterthought/cucumber/ReportBuilder.java
--- a/src/main/java/net/masterthought/cucumber/ReportBuilder.java
+++ b/src/main/java/net/masterthought/cucumber/ReportBuilder.java
@@ -177,4 +177,6 @@
             LOG.log(Level.FINE, "", e);
         } catch (IOException e) {
             throw new ValidationException(e);
+        } catch (IllegalArgumentException e) {
+            throw new ValidationException(e);
         }
     }
```