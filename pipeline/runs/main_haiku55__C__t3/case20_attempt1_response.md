XStream 1.4.19 enables its security framework by default and rejects deserialization of classes that are not explicitly allowed. The test serializes and deserializes `LogPanelPreferenceModel`, so the new version throws `ForbiddenClassException`. The fix allows the project's own `org.apache.log4j.chainsaw` package on the test's XStream instance. The dependency stays at 1.4.19 and the test's assertions are unchanged.

```diff
diff --git a/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java b/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java
--- a/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java
+++ b/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java
@@ -39,2 +39,3 @@
         XStream stream = new XStream(new DomDriver());
+        stream.allowTypesByWildcard(new String[] {"org.apache.log4j.chainsaw.**"});
         String xml = stream.toXML(model);
```