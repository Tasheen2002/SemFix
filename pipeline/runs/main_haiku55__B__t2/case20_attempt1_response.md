XStream 1.4.18 and later enforce a type whitelist by default, so `LogPanelPreferenceModel` is rejected during `fromXML`. The fix is to allow the chainsaw package and the JDK types the model uses in the test's XStream instance. Production code and the dependency version are unchanged.

```diff
diff --git a/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java b/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java
--- a/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java
+++ b/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java
@@ -40,3 +40,4 @@
         XStream stream = new XStream(new DomDriver());
+        stream.allowTypesByWildcard(new String[] {"org.apache.log4j.**", "java.**"});
         String xml = stream.toXML(model);
```