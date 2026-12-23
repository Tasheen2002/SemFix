The H2 2.x driver caps `VARCHAR` precision at 1048576, but `StoredData.data` declares `length = 10000000`. H2 rejects the `CREATE TABLE` statement, so the `GS_STORED_DATA` table is never created, which causes the second "Table not found" error. Lowering the column length to the H2 2.x maximum fixes the DDL, and the table then exists for the tests.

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