The dependency update to H2 2.x enforces a maximum VARCHAR length of 1048576. `StoredData.data` is declared with `length = 10000000`, so the `CREATE TABLE` statement fails. The `GS_STORED_DATA` "not found" error is most likely a knock-on effect of that failed DDL. Reducing the column length to the H2 2.x maximum fixes the DDL. I haven't run the tests, and the hunk line numbers are estimated from the file as shown.

```diff
diff --git a/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java b/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
--- a/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
+++ b/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
@@ -61,5 +61,5 @@
     private Long id;
 
-    @Column(name = "stored_data", nullable = false, updatable = true, length = 10000000)
+    @Column(name = "stored_data", nullable = false, updatable = true, length = 1048576)
     private String data;
 
```