The H2 2.x error comes from the `@Column` length on `StoredData.data`. H2 2.x caps VARCHAR precision at 1048576, while 1.3.175 accepted 10000000. The fix lowers the length to the new maximum, which PostgreSQL also accepts. The `GS_STORED_DATA not found` error most likely follows from the failed schema creation, so it should resolve too.

```diff
diff --git a/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java b/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
--- a/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
+++ b/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
@@ -60,5 +60,5 @@
     @Id
     private Long id;
 
-    @Column(name = "stored_data", nullable = false, updatable = true, length = 10000000)
+    @Column(name = "stored_data", nullable = false, updatable = true, length = 1048576)
     private String data;
```