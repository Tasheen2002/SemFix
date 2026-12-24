H2 2.x rejects a `VARCHAR` precision above 1048576, but H2 1.3 accepted the `length = 10000000` on `StoredData.data`. The table creation fails on that DDL, so the later "Table GS_STORED_DATA not found" errors follow from it. Capping the column length at H2's maximum of 1048576 lets the schema be created. The mapping stays a `String` column, so no test expectations change.

```diff
diff --git a/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java b/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
--- a/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
+++ b/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
@@ -55,7 +55,7 @@
     @Id
     private Long id;
 
-    @Column(name = "stored_data", nullable = false, updatable = true, length = 10000000)
+    @Column(name = "stored_data", nullable = false, updatable = true, length = 1048576)
     private String data;
 
     @OneToOne(optional = false)
```