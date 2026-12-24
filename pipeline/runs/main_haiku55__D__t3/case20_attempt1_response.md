XStream 1.4.19 enables its security framework by default, so `fromXML` rejects `LogPanelPreferenceModel` (the failure is at line 47, the deserialization call). The fix is to explicitly allow the `org.apache.log4j` types in the test's XStream instance. The dependency stays at 1.4.19.

```diff
diff --git a/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java b/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java
--- a/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java
+++ b/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java
@@ -43,2 +43,3 @@
         XStream stream = new XStream(new DomDriver());
+        stream.allowTypesByWildcard(new String[] {"org.apache.log4j.**"});
         String xml = stream.toXML(model);
```