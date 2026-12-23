The failure comes from DDL generated for the `GS_STORED_DATA` table. H2 2.x rejects a column precision of `10000000` because the maximum for character and binary types is `1048576`. H2 1.3.175 accepted it. The "Table not found" error is a knock-on effect: the `CREATE TABLE` fails, so the table never exists.

The entity source wasn't among the files provided, so the path, line, and surrounding context below are inferred from the error message and the GeoStore layout. Check them against the repository before applying. The fix caps the column length at H2 2.x's limit. If the stored payloads can exceed about 1 MB, a `@Lob` mapping (CLOB) would be the alternative, but that changes the production schema too.

```diff
diff --git a/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java b/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
--- a/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
+++ b/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
@@ -1,3 +1,3 @@
 @Entity
 @Table(name = "GS_STORED_DATA")
-@Column(name = "data", length = 10000000)
+@Column(name = "data", length = 1048576)
```