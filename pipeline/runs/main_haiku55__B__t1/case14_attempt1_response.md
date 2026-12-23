The failure comes from H2 2.x, which caps `VARCHAR` precision at 1048576. H2 1.3 accepted larger values. A column mapped with `length = 10000000` (most likely the `data` column of the `GS_STORED_DATA` entity) makes the generated DDL fail. The table is never created, so later statements fail with "Table GS_STORED_DATA not found". The fix is to lower the length to the H2 2.x maximum.

I did not receive the entity source, so the diff below is a best guess at its location and exact text. Please check it against `src/core/model/.../StoredData.java` before applying. If the mapping is a `@Lob`/CLOB, the column should be left as a LOB rather than given a `VARCHAR` length.

```diff
diff --git a/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java b/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
--- a/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
+++ b/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
@@ -1,4 +1,4 @@
 @Entity
 @Table(name = "GS_STORED_DATA")
-@Column(name = "data", length = 10000000)
+@Column(name = "data", length = 1048576)
```