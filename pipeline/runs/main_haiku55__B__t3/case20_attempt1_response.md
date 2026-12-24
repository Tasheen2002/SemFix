The failure comes from XStream 1.4.19's default security. Marshalling still works, but unmarshalling `LogPanelPreferenceModel` is now rejected with `ForbiddenClassException` because the class isn't on the allow-list. The test fails at line 47, which is the `fromXML` call. The fix is to explicitly allow the `org.apache.log4j.chainsaw` package on the test's XStream instance. I used a wildcard so nested types in that package are also covered. The dependency version and the test's assertions are unchanged.

```diff
diff --git a/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java b/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java
--- a/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java
+++ b/src/test/java/org/apache/log4j/chainsaw/LogPanelPreferenceModelTest.java
@@ -43,3 +43,4 @@
         XStream stream = new XStream(new DomDriver());
+        stream.allowTypesByWildcard(new String[] {"org.apache.log4j.chainsaw.**"});
         String xml = stream.toXML(model);
 //        System.out.println(xml);
```