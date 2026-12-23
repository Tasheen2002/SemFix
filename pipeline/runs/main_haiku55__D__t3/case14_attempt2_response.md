H2 2.x enforces a maximum VARCHAR precision of 1048576. The entity maps `stored_data` as `VARCHAR(10000000)`, which H2 1.3 accepted but H2 2.x rejects. Schema creation then fails, so the `GS_STORED_DATA` table is never created and later tests report it as missing. I'm lowering the column length to the H2 2.x maximum, 1048576. This keeps the H2 2.0.206 dependency and changes only the mapping.

```diff
diff --git a/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java b/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
--- a/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
+++ b/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
@@ -59,7 +59,7 @@
     @Id
     private Long id;
 
-    @Column(name = "stored_data", nullable = false, updatable = true, length = 10000000)
+    @Column(name = "stored_data", nullable = false, updatable = true, length = 1048576)
     private String data;
 
     @OneToOne(optional = false)
```