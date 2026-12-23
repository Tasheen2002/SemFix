H2 2.x caps VARCHAR precision at 1048576, but `StoredData.data` declares `length = 10000000`. H2 1.x accepted that length, so schema creation now fails. The "Table GS_STORED_DATA not found" error is likely a knock-on effect: the table is never created when its DDL is rejected. Lowering the length to the H2 maximum fixes both. This assumes stored values stay under 1 MB; if they can be larger, mapping the field as a `@Lob` (CLOB) would be the alternative.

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
     @JoinColumn(foreignKey=@ForeignKey(name="fk_data_resource"))
     private Resource resource;
```