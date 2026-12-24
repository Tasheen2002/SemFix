The `org.json` 20230227 release makes `JSONObject.getString()` throw when the value is not a string. The session fixtures use numeric ids (`"id": 1`), so `getString("id")` fails in `listSession` and `getSession`. The fix is to read the id with `get("id")`, which returns the raw value. `StringBuilder.append(Object)` then renders it as `0` or `1`, the same text the tests expect.

```diff
diff --git a/src/main/java/org/geoserver/shell/ScriptCommands.java b/src/main/java/org/geoserver/shell/ScriptCommands.java
--- a/src/main/java/org/geoserver/shell/ScriptCommands.java
+++ b/src/main/java/org/geoserver/shell/ScriptCommands.java
@@ -297,5 +297,5 @@
             JSONObject jsonObject = jsonArray.getJSONObject(i);
-            builder.append(jsonObject.getString("id")).append(" ")
+            builder.append(jsonObject.get("id")).append(" ")
                     .append(jsonObject.get("engine"))
                     .append(OsUtils.LINE_SEPARATOR);
         }
@@ -312,6 +312,6 @@
         JSONObject jsonObject = new JSONObject(result);
         StringBuilder builder = new StringBuilder();
-        builder.append(jsonObject.getString("id")).append(" ")
+        builder.append(jsonObject.get("id")).append(" ")
                 .append(jsonObject.get("engine"))
                 .append(OsUtils.LINE_SEPARATOR);
         return builder.toString();
```