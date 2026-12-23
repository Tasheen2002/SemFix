H2 2.x enforces a maximum precision of 1048576 for `VARCHAR`/`VARBINARY` columns, while 1.3.x accepted larger values. Hibernate's schema export (hbm2ddl) emits a column sized to 10000000, which H2 2.x rejects. The `GS_STORED_DATA` "table not found" error is likely a consequence: the CREATE TABLE statement fails, so the table never exists.

The fix reduces the column length to H2 2.x's maximum. The entity source wasn't among the provided files, so the path and the `@Column` line below are inferred from the error and the table name, not verified. If the path or line differs, adjust the hunk to match the actual mapping.

```diff
diff --git a/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java b/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
--- a/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
+++ b/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
@@ -1,1 +1,1 @@
-    @Column(length = 10000000)
+    @Column(length = 1048576)
```