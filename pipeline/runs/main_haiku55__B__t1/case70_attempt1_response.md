`org.json` 20230227 made `JSONObject.getString()` strict: it throws when the value isn't a JSON string. The session `id` values in `sessions.json` and `session.json` are unquoted integers, so `getString("id")` now throws. The fix is to read `id` with `get("id")`, which returns the raw value, and let `StringBuilder.append(Object)` render it. The output stays the same (`0 groovy`, `1 groovy`), and the `engine` field already used `get()`.

```diff
diff --git a/src/main/java/org/geoserver/shell/ScriptCommands.java b/src/main/java/org/geoserver/shell/ScriptCommands.java
--- a/src/main/java/org/geoserver/shell/ScriptCommands.java
+++ b/src/main/java/org/geoserver/shell/ScriptCommands.java
@@ -296,3 +296,3 @@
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
```