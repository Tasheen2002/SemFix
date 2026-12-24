The H2 2.x upgrade rejects column lengths above 1048576. Hibernate's generated DDL for `GS_STORED_DATA` declares a column with length 10000000, so table creation fails, and every test that touches that table then reports "Table not found". The fix is to cap the column length at H2's limit.

I could not see the entity source, so the diff below targets the likely location, `StoredData.java`, and its context lines are a best guess. Check that line against the real file before applying it.

```diff
diff --git a/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java b/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
--- a/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
+++ b/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
@@ -1,1 +1,1 @@
-    @Column(name = "data", length = 10000000)
+    @Column(name = "data", length = 1048576)
```