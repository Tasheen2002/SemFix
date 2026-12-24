XStream 1.4.18 and later enforce a security allowlist, so deserializing `org.apache.log4j.chainsaw.LogPanelPreferenceModel` is now rejected with `ForbiddenClassException`. The fix is to allow that package in the test's XStream instance. The test's assertions and the dependency version stay the same. I have not seen `LogPanelPreferenceModel` itself, so I used a wildcard for the package rather than only the one class, which also covers any nested types it uses.

```diff
diff --git a/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java b/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java
--- a/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java
+++ b/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java
@@ -44,3 +44,4 @@
         XStream stream = new XStream(new DomDriver());
+        stream.allowTypesByWildcard(new String[] {"org.apache.log4j.chainsaw.**"});
         String xml = stream.toXML(model);
         //        System.out.println(xml);
```