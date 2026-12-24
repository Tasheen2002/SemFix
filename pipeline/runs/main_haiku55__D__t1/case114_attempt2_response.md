The H2 2.x parser rejects `VARCHAR` lengths above 1048576. `StoredData.data` is declared with `length = 10000000`, so schema generation fails. The `GS_STORED_DATA not found` error is a knock-on effect: the table is never created. Lowering the length to H2's maximum of 1048576 fixes the DDL. The column still accepts up to 1 MB of text, which should cover the test data, though the length limit is a real behavior difference from H2 1.3.

```diff
diff --git a/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java b/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
--- a/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
+++ b/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
@@ -59,7 +59,7 @@
 @Id
 private Long id;
 
-@Column(name = "stored_data", nullable = false, updatable = true, length = 10000000)
+@Column(name = "stored_data", nullable = false, updatable = true, length = 1048576)
 private String data;
 
 @OneToOne(optional = false)
```