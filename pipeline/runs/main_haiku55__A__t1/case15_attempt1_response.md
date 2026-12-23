The slf4j-api bump to 2.0.5 is incompatible with the pinned `logback-classic` 1.2.11, which only ships the SLF4J 1.7 `StaticLoggerBinder`. SLF4J 2.x ignores that binding, so no provider is found and it falls back to NOP. The tests then cast the NOP logger to logback's `Logger`, which fails, and the static logger setup in the `ServiceResource*Test` classes fails too. The fix is to upgrade `logback-classic` to 1.4.5, which implements the SLF4J 2.0 provider interface and pairs with slf4j-api 2.0.5. The slf4j dependency itself is unchanged.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -150,7 +150,7 @@
         <dependency>
             <groupId>ch.qos.logback</groupId>
             <artifactId>logback-classic</artifactId>
-            <version>1.2.11</version>
+            <version>1.4.5</version>
         </dependency>
         <dependency>
             <groupId>uk.gov.service.notify</groupId>
```