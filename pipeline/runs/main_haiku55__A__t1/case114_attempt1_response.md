The H2 2.x upgrade rejects column precisions above its limit of 1048576. The `GS_STORED_DATA` table is most likely a `length = 10000000` column in the `StoredData` entity, and Hibernate's schema export (the `hbm2ddl` step) fails on it. The table is then never created, which explains the second "Table not found" error. Lowering the length to the H2 maximum fixes both. The entity file wasn't among the files provided, so the path and line below are inferred from the GeoStore layout and may need adjusting to match the real file.

```diff
diff --git a/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java b/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
--- a/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
+++ b/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
@@ -1,1 +1,1 @@
-    @Column(name = "DATA", length = 10000000)
+    @Column(name = "DATA", length = 1048576)
```