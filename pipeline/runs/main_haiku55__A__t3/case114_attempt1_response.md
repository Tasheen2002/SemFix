The failure comes from H2 2.x rejecting a column length of 10000000. H2 1.x accepted large VARCHAR precisions, but H2 2.x caps VARCHAR at 1048576. Schema creation therefore fails, which is why `GS_STORED_DATA` is reported as missing. The fix is to lower the declared length to the H2 2.x maximum.

The entity source wasn't included in the provided files, so the path and line below are my best inference from the error and the GeoStore layout. Verify the path and the exact `@Column` line before applying.

```diff
diff --git a/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java b/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
--- a/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
+++ b/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
@@ -1,1 +1,1 @@
-    @Column(name = "DATA", length = 10000000)
+    @Column(name = "DATA", length = 1048576)
```