H2 2.x enforces a maximum VARCHAR precision of 1048576, while H2 1.3 accepted the 10000000 length on `StoredData.data`. The table creation fails on that DDL, so `GS_STORED_DATA` is never created, which explains the second "table not found" error. I'm reducing the column length to the H2 2.x maximum. This keeps the H2 2.0.206 dependency and does not change test expectations.

```diff
diff --git a/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java b/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
--- a/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
+++ b/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
@@ -60,5 +60,5 @@
     private Long id;
 
-    @Column(name = "stored_data", nullable = false, updatable = true, length = 10000000)
+    @Column(name = "stored_data", nullable = false, updatable = true, length = 1048576)
     private String data;
 
```