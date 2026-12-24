The 1.4.19 release enforces XStream's security framework by default, so unmarshalling the `org.apache.log4j.chainsaw.LogPanelPreferenceModel` class is rejected unless it is explicitly allowed. The fix is to allow the Chainsaw package in the test's XStream instance. The dependency stays at 1.4.19 and no assertions change.

```diff
diff --git a/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java b/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java
--- a/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java
+++ b/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java
@@ -42,2 +42,3 @@
         XStream stream = new XStream(new DomDriver());
+        stream.allowTypesByWildcard(new String[] {"org.apache.log4j.chainsaw.**"});
         String xml = stream.toXML(model);
```