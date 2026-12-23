The H2 2.x error is a column precision limit. H2 2.x caps `VARCHAR` at 1048576 characters, but an entity mapped to `GS_STORED_DATA` declares `length = 10000000`, so Hibernate's generated `CREATE TABLE` fails. The second error (`Table "GS_STORED_DATA" not found`) is a knock-on effect: the table is never created. Lowering the length to H2's maximum fixes both.

The entity source file was not included in the project files, so the path, line number, and exact indentation below are inferred from the error messages and may need adjusting before the patch applies.

```diff
diff --git a/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java b/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
--- a/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
+++ b/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
@@ -40,1 +40,1 @@
-    @Column(name = "data", length = 10000000)
+    @Column(name = "data", length = 1048576)
```