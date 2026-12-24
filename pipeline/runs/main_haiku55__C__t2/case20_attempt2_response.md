The XStream 1.4.19 security framework rejects classes that aren't on its allow-list, and `LogPanelPreferenceModel` is now blocked. The fix is to allow the `org.apache.log4j` package in the test's XStream instance before serializing. The change is confined to the test, and the dependency stays at 1.4.19.

```diff
diff --git a/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java b/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java
--- a/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java
+++ b/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java
@@ -42,3 +42,4 @@
         XStream stream = new XStream(new DomDriver());
+        stream.allowTypesByWildcard(new String[] {"org.apache.log4j.**"});
         String xml = stream.toXML(model);
 //        System.out.println(xml);
```