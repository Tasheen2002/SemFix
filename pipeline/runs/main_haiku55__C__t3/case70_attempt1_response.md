The failure comes from `JSONObject.getString("id")`. In org.json 20230227, `getString` throws when the value isn't a `String`, but `sessions.json` and `session.json` store `id` as an integer. The older version converted it to text. The fix is to read `id` with `get("id")`, which returns the raw value, and let `append` render it as text. This keeps the output identical ("0 groovy", "1 groovy") and leaves the dependency version unchanged.

```diff
diff --git a/src/main/java/org/geoserver/shell/ScriptCommands.java b/src/main/java/org/geoserver/shell/ScriptCommands.java
--- a/src/main/java/org/geoserver/shell/ScriptCommands.java
+++ b/src/main/java/org/geoserver/shell/ScriptCommands.java
@@ -296,7 +296,7 @@
             JSONObject jsonObject = jsonArray.getJSONObject(i);
-            builder.append(jsonObject.getString("id")).append(" ")
+            builder.append(jsonObject.get("id")).append(" ")
                     .append(jsonObject.get("engine"))
                     .append(OsUtils.LINE_SEPARATOR);
         }
@@ -312,7 +312,7 @@
         JSONObject jsonObject = new JSONObject(result);
         StringBuilder builder = new StringBuilder();
-        builder.append(jsonObject.getString("id")).append(" ")
+        builder.append(jsonObject.get("id")).append(" ")
                 .append(jsonObject.get("engine"))
                 .append(OsUtils.LINE_SEPARATOR);
         return builder.toString();
```