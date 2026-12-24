The `org.json` 20230227 release made `JSONObject.getString()` strict: it throws `JSONException` when the value is not a string. The session JSON fixtures store `id` as a number (`id: 0`, `id: 1`), so `getString("id")` fails in `listSession` and `getSession`. The fix is to read `id` with `get("id")`, which returns the raw value, and let `StringBuilder.append(Object)` format it. The output stays the same (`0 groovy`, `1 groovy`), and the dependency version is unchanged.

```diff
diff --git a/src/main/java/org/geoserver/shell/ScriptCommands.java b/src/main/java/org/geoserver/shell/ScriptCommands.java
--- a/src/main/java/org/geoserver/shell/ScriptCommands.java
+++ b/src/main/java/org/geoserver/shell/ScriptCommands.java
@@ -294,7 +294,7 @@
             JSONObject jsonObject = jsonArray.getJSONObject(i);
-            builder.append(jsonObject.getString("id")).append(" ")
+            builder.append(jsonObject.get("id")).append(" ")
                     .append(jsonObject.get("engine"))
                     .append(OsUtils.LINE_SEPARATOR);
         }
@@ -310,7 +310,7 @@
         JSONObject jsonObject = new JSONObject(result);
         StringBuilder builder = new StringBuilder();
-        builder.append(jsonObject.getString("id")).append(" ")
+        builder.append(jsonObject.get("id")).append(" ")
                 .append(jsonObject.get("engine"))
                 .append(OsUtils.LINE_SEPARATOR);
         return builder.toString();
```