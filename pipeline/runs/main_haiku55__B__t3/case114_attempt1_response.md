The 2.x upgrade enforces a maximum precision of 1048576 for `VARCHAR`. Hibernate's schema export (`hbm2ddl`) generates the `GS_STORED_DATA` table with a text column declared as `length = 10000000`, so the `CREATE TABLE` fails. The "Table not found" error is a knock-on effect of that failed DDL. The fix is to cap the column length at the H2 2.x limit.

I could not see the entity source, so the file path and the exact context lines below are my best inference from the table name and the error message. Verify them against the repository before applying. The change could also be made with `@Lob` if the full 10 MB capacity is needed.

```diff
diff --git a/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java b/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
--- a/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
+++ b/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
@@ -1,1 +1,1 @@
-    @Column(name = "data", length = 10000000)
+    @Column(name = "data", length = 1048576)
```