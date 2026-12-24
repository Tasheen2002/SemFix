The `org.json` 20230227 release is stricter than 20090211: `JSONObject.getString(key)` now throws when the value is not a JSON string. The session fixtures use numeric ids (`"id": 1`), so `getString("id")` fails in `listSession` and `getSession`. The fix is to read the id with `get("id")`, which returns the raw value, and let `StringBuilder.append(Object)` format it. The output is unchanged for string ids, and the `engine` field already uses `get`.

```diff
diff --git a/src/main/java/org/geoserver/shell/ScriptCommands.java b/src/main/java/org/geoserver/shell/ScriptCommands.java
--- a/src/main/java/org/geoserver/shell/ScriptCommands.java
+++ b/src/main/java/org/geoserver/shell/ScriptCommands.java
@@ -297,4 +297,4 @@
             JSONObject jsonObject = jsonArray.getJSONObject(i);
-            builder.append(jsonObject.getString("id")).append(" ")
+            builder.append(jsonObject.get("id")).append(" ")
                     .append(jsonObject.get("engine"))
                     .append(OsUtils.LINE_SEPARATOR);
@@ -312,5 +312,5 @@
         JSONObject jsonObject = new JSONObject(result);
         StringBuilder builder = new StringBuilder();
-        builder.append(jsonObject.getString("id")).append(" ")
+        builder.append(jsonObject.get("id")).append(" ")
                 .append(jsonObject.get("engine"))
                 .append(OsUtils.LINE_SEPARATOR);
```