The failing calls are `jsonObject.getString("id")` in `listSession` and `getSession`. Since org.json 20230227, `getString` throws when the value is not a JSON string, and the test fixtures use numeric ids (`id: 0`, `id: 1`). The fix is to read `id` with `get("id")`, which returns the raw value, as the code already does for `engine`. Appending that value to the `StringBuilder` produces the same text as before (`0 groovy`, `1 python`).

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