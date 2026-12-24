The root cause is most likely a column length that H2 2.x rejects. H2 2.x caps character and binary column precision at 1048576, while H2 1.3.175 accepted larger values. The `Precision ("10000000")` error means a mapping declares `length = 10000000`, and the `GS_STORED_DATA` table is missing because its DDL fails at creation time. The entity source wasn't included in the provided files, so the diff below is a best-effort guess at the path and context. Verify the file and line before applying it.

```diff
diff --git a/src/core/persistence/src/main/java/it/geosolutions/geostore/core/model/StoredData.java b/src/core/persistence/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
--- a/src/core/persistence/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
+++ b/src/core/persistence/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
@@ -30,7 +30,7 @@
     @Id
     @GeneratedValue
     private long id;
-    @Column(name = "DATA", length = 10000000)
+    @Column(name = "DATA", length = 1048576)
     private String data;
```