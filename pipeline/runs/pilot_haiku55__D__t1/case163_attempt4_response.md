The previous patch referenced `JSONParser.ACCEPT_NON_NATURAL_DEPTH`, which does not exist in json-smart 2.4.9, so the module failed to compile. The 2.4.9 parser rejects some legitimate nested JSON with "Malicious payload, having non natural depths". This patch reads the input once, parses it in the existing RFC4627 mode, and only if that specific depth error occurs, retries with `MODE_PERMISSIVE`. Other parse errors are still reported as before. No new API or constant is referenced.

```diff
diff --git a/json/src/main/java/org/btrplace/json/JSONObjectConverter.java b/json/src/main/java/org/btrplace/json/JSONObjectConverter.java
--- a/json/src/main/java/org/btrplace/json/JSONObjectConverter.java
+++ b/json/src/main/java/org/btrplace/json/JSONObjectConverter.java
@@ -11,4 +11,5 @@
 import net.minidev.json.parser.ParseException;
 
+import java.io.IOException;
 import java.io.Reader;
 import java.io.StringReader;
@@ -60,14 +61,35 @@
      * @throws JSONConverterException if the stream cannot be parsed
      */
     default E fromJSON(Reader r) throws JSONConverterException {
-        try {
-            JSONParser p = new JSONParser(JSONParser.MODE_RFC4627);
-            Object o = p.parse(r);
-            if (!(o instanceof JSONObject)) {
-                throw new JSONConverterException("Unable to parse a JSON object");
-            }
-            return fromJSON((JSONObject) o);
-        } catch (ParseException ex) {
-            throw new JSONConverterException(ex);
-        }
+        String buf;
+        try {
+            StringBuilder sb = new StringBuilder();
+            char[] cbuf = new char[4096];
+            int n;
+            while ((n = r.read(cbuf)) != -1) {
+                sb.append(cbuf, 0, n);
+            }
+            buf = sb.toString();
+        } catch (IOException e) {
+            throw new JSONConverterException(e);
+        }
+        Object o;
+        try {
+            o = new JSONParser(JSONParser.MODE_RFC4627).parse(buf);
+        } catch (ParseException ex) {
+            if (ex.getMessage() == null || !ex.getMessage().contains("non natural depths")) {
+                throw new JSONConverterException(ex);
+            }
+            // json-smart 2.4.9+ rejects valid models nested at "non natural" depths:
+            // fall back to the permissive mode for those documents only.
+            try {
+                o = new JSONParser(JSONParser.MODE_PERMISSIVE).parse(buf);
+            } catch (ParseException ex2) {
+                throw new JSONConverterException(ex2);
+            }
+        }
+        if (!(o instanceof JSONObject)) {
+            throw new JSONConverterException("Unable to parse a JSON object");
+        }
+        return fromJSON((JSONObject) o);
     }
```