H2 2.x caps VARCHAR precision at 1048576, but `StoredData.data` declares `length = 10000000`. H2 1.3 accepted that length, while 2.x rejects it when creating the `gs_stored_data` table. The "Table not found" error is most likely a consequence of that failed DDL. Lowering the length to H2's maximum keeps the column a string and fixes the schema creation.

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