The `stored_data` column is declared with `length = 10000000`. Hibernate's DDL turns that into `varchar(10000000)`, and H2 2.x rejects any VARCHAR precision above 1048576. The table is never created, which is why the later inserts fail with "Table GS_STORED_DATA not found". Lowering the length to H2's maximum of 1048576 lets the schema generate, and the missing-table error should go away with it. This does cap the column at about 1 MB, so the larger limit is lost on Postgres as well.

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