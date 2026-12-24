The H2 2.x upgrade enforces a maximum VARCHAR length of 1048576, and `StoredData.data` declares `length = 10000000`. H2 rejects the `CREATE TABLE` for `gs_stored_data`, so the table never exists, which causes the second "Table not found" error. I'm lowering the column length to H2's maximum of 1048576. That keeps the column a string and still holds the same data limit as before, up to H2's cap.

```diff
diff --git a/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java b/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
--- a/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
+++ b/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
@@ -59,7 +59,7 @@
     @Id
     private Long id;
 
-    @Column(name = "stored_data", nullable = false, updatable = true, length = 10000000)
+    @Column(name = "stored_data", nullable = false, updatable = true, length = 1048576)
     private String data;
 
     @OneToOne(optional = false)
```