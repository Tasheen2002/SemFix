XStream 1.4.18 and later enforce a type allowlist, so `LogPanelPreferenceModel` is rejected during `fromXML` unless it is explicitly permitted. The fix is to allow the `org.apache.log4j.chainsaw` package on the test's XStream instance. This keeps the XStream version and the test assertions unchanged. I haven't seen the production code that persists this model, so if it also uses a bare `new XStream(...)`, it would need the same allowance.

```diff
diff --git a/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java b/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java
--- a/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java
+++ b/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java
@@ -40,1 +40,2 @@
         XStream stream = new XStream(new DomDriver());
+        stream.allowTypesByWildcard(new String[] {"org.apache.log4j.chainsaw.**"});
```