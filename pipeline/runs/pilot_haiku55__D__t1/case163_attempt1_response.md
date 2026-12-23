json-smart 2.4.9 added a hardening check that rejects payloads whose nesting depth it considers "non natural". The large instance JSON files used by these tests trip that check. The inputs are trusted local files, so the converter can opt into accepting non-natural depths while keeping the updated 2.4.9 dependency. I haven't verified the `ACCEPT_NON_NATURAL_DEPTH` constant name against the 2.4.9 jar, so this is the part most likely to need adjustment if the build reports a missing symbol.

```diff
diff --git a/json/src/main/java/org/btrplace/json/JSONObjectConverter.java b/json/src/main/java/org/btrplace/json/JSONObjectConverter.java
--- a/json/src/main/java/org/btrplace/json/JSONObjectConverter.java
+++ b/json/src/main/java/org/btrplace/json/JSONObjectConverter.java
@@ -61,7 +61,7 @@
      */
     default E fromJSON(Reader r) throws JSONConverterException {
         try {
-            JSONParser p = new JSONParser(JSONParser.MODE_RFC4627);
+            JSONParser p = new JSONParser(JSONParser.MODE_RFC4627 | JSONParser.ACCEPT_NON_NATURAL_DEPTH);
             Object o = p.parse(r);
             if (!(o instanceof JSONObject)) {
                 throw new JSONConverterException("Unable to parse a JSON object");
```