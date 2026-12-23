The 2.4.9 release added a nesting-depth check to `JSONParser`, and the default `fromJSON(Reader)` in `JSONObjectConverter` parses with a plain `MODE_RFC4627` parser. The large btrplace instance payloads trip that check. The fix is to add the parser flag that accepts non-natural depths when parsing. This keeps json-smart at 2.4.9 and does not change the parsed content. I'm not fully certain of the exact flag name in 2.4.9, so this patch needs a build run to confirm it compiles.

```diff
diff --git a/json/src/main/java/org/btrplace/json/JSONObjectConverter.java b/json/src/main/java/org/btrplace/json/JSONObjectConverter.java
--- a/json/src/main/java/org/btrplace/json/JSONObjectConverter.java
+++ b/json/src/main/java/org/btrplace/json/JSONObjectConverter.java
@@ -62,4 +62,4 @@
     default E fromJSON(Reader r) throws JSONConverterException {
         try {
-            JSONParser p = new JSONParser(JSONParser.MODE_RFC4627);
+            JSONParser p = new JSONParser(JSONParser.MODE_RFC4627 | JSONParser.ACCEPT_NON_NATURAL_DEPTH);
             Object o = p.parse(r);
```