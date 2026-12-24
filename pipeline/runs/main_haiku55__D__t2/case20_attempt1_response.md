XStream 1.4.19 enables its security framework by default and rejects classes that are not explicitly allowed. The test's `XStream` instance therefore refuses to deserialize `LogPanelPreferenceModel`. The fix is to allow the `org.apache.log4j` package types on that instance. Only the test setup changes; the assertions stay the same.

```diff
diff --git a/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java b/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java
--- a/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java
+++ b/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java
@@ -43,2 +43,3 @@
         XStream stream = new XStream(new DomDriver());
+        stream.allowTypesByWildcard(new String[] {"org.apache.log4j.**"});
         String xml = stream.toXML(model);
```