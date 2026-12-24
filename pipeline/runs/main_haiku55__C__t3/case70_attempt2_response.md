The `org.json` 20230227 release no longer coerces numeric values to strings. `JSONObject.getString("id")` throws when `id` is an `Integer`, as it is in `sessions.json` and `session.json`. The fix is to read `id` with `get(...)`, which returns the raw value, and let `StringBuilder.append(Object)` format it. The output stays the same (`0 groovy`, `1 groovy`).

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
@@ -313,4 +313,4 @@
         StringBuilder builder = new StringBuilder();
-        builder.append(jsonObject.getString("id")).append(" ")
+        builder.append(jsonObject.get("id")).append(" ")
                 .append(jsonObject.get("engine"))
                 .append(OsUtils.LINE_SEPARATOR);
```