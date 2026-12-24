XStream 1.4.18+ enforces a type allowlist by default, so `LogPanelPreferenceModel` is rejected during `fromXML`. The fix is to allow the `org.apache.log4j.chainsaw` package on the test's XStream instance. The assertions are unchanged, and the dependency stays at 1.4.19.

```diff
diff --git a/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java b/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java
--- a/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java
+++ b/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java
@@ -43,2 +43,3 @@
         XStream stream = new XStream(new DomDriver());
+        stream.allowTypesByWildcard(new String[] {"org.apache.log4j.chainsaw.**"});
         String xml = stream.toXML(model);
```