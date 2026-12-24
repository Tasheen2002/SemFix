The `org.json` 20230227 release made `JSONObject.getString(key)` strict: it throws unless the value is a JSON string. The session payloads in `sessions.json` and `session.json` store `id` as a number, so `getString("id")` fails in `listSession` and `getSession`. The fix is to read `id` with `get("id")`, which returns the raw value, and let `StringBuilder.append(Object)` render it. Output stays the same (`0 groovy`, `1 groovy`). The `name` lookups in the script listings are string values, so they are unaffected.

```diff
diff --git a/src/main/java/org/geoserver/shell/ScriptCommands.java b/src/main/java/org/geoserver/shell/ScriptCommands.java
--- a/src/main/java/org/geoserver/shell/ScriptCommands.java
+++ b/src/main/java/org/geoserver/shell/ScriptCommands.java
@@ -297,3 +297,3 @@
             JSONObject jsonObject = jsonArray.getJSONObject(i);
-            builder.append(jsonObject.getString("id")).append(" ")
+            builder.append(jsonObject.get("id")).append(" ")
                     .append(jsonObject.get("engine"))
@@ -312,4 +312,4 @@
         JSONObject jsonObject = new JSONObject(result);
         StringBuilder builder = new StringBuilder();
-        builder.append(jsonObject.getString("id")).append(" ")
+        builder.append(jsonObject.get("id")).append(" ")
                 .append(jsonObject.get("engine"))
                 .append(OsUtils.LINE_SEPARATOR);
diff --git a/src/main/java/org/geoserver/shell/ScriptCommands.java b/src/main/java/org/geoserver/shell/ScriptCommands.java
```