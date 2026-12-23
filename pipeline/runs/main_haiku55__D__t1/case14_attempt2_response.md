H2 2.x caps `VARCHAR` length at 1048576 (1M). The `StoredData.data` column is declared with `length = 10000000`, so the schema DDL fails. That failed `CREATE TABLE` is also why `GS_STORED_DATA` is later reported as not found. Lowering the length to the H2 2.x maximum fixes both errors. This assumes no test stores more than 1 MB in that field.

```diff
diff --git a/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java b/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
--- a/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
+++ b/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
@@ -60,7 +60,7 @@
     @Id
     private Long id;
 
-    @Column(name = "stored_data", nullable = false, updatable = true, length = 10000000)
+    @Column(name = "stored_data", nullable = false, updatable = true, length = 1048576)
     private String data;
 
     @OneToOne(optional = false)
```