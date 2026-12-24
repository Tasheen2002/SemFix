The updated `org.json` (20230227) throws when `getString` is called on a non-string value. The session JSON fixtures store `id` as a number, so `getString("id")` now fails. The fix is to read `id` with `get("id")` and append it as an object, which produces the same text (`"0"`, `"1"`) for both integer and string ids. The `engine` field already uses `get`, so this matches the existing code.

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