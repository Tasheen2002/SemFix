The 20230227 release of `org.json` tightened `JSONObject.getString()`: it now throws when the value is not a JSON string. The session fixtures store `id` as a number (`"id": 0`, `"id": 1`), so `getString("id")` fails in `listSession` and `getSession`. The fix is to read `id` with `get("id")` and append it as an object. `StringBuilder.append(Object)` produces the same `"0"` / `"1"` text, so the expected output is unchanged and the test fixtures stay as they are.

```diff
diff --git a/src/main/java/org/geoserver/shell/ScriptCommands.java b/src/main/java/org/geoserver/shell/ScriptCommands.java
--- a/src/main/java/org/geoserver/shell/ScriptCommands.java
+++ b/src/main/java/org/geoserver/shell/ScriptCommands.java
@@ -295,7 +295,7 @@
         for (int i = 0; i < jsonArray.length(); i++) {
             JSONObject jsonObject = jsonArray.getJSONObject(i);
-            builder.append(jsonObject.getString("id")).append(" ")
+            builder.append(jsonObject.get("id")).append(" ")
                     .append(jsonObject.get("engine"))
                     .append(OsUtils.LINE_SEPARATOR);
         }
@@ -311,7 +311,7 @@
         JSONObject jsonObject = new JSONObject(result);
         StringBuilder builder = new StringBuilder();
-        builder.append(jsonObject.getString("id")).append(" ")
+        builder.append(jsonObject.get("id")).append(" ")
                 .append(jsonObject.get("engine"))
                 .append(OsUtils.LINE_SEPARATOR);
         return builder.toString();
```