The failure comes from XStream 1.4.18 and later, which enables a default security framework and rejects classes that are not explicitly allowed. `LogPanelPreferenceModel` is therefore forbidden during `fromXML`. The fix allowlists that class on the test's XStream instance. The test's assertions are unchanged, and the XStream version stays at 1.4.19.

I have not seen the application code that persists preferences with XStream. If it serializes `LogPanelPreferenceModel` outside this test, it will need the same allowlisting.

```diff
diff --git a/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java b/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java
--- a/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java
+++ b/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java
@@ -43,2 +43,3 @@
         XStream stream = new XStream(new DomDriver());
+        stream.allowTypes(new Class[] {LogPanelPreferenceModel.class});
         String xml = stream.toXML(model);
```