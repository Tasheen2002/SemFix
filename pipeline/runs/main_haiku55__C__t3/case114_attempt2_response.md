H2 2.x rejects column precisions above 1048576, but `StoredData` declares `length = 10000000` on `stored_data`. Hibernate generates `varchar(10000000)` during schema creation, the DDL fails, and the table is never created, which explains the "Table GS_STORED_DATA not found" errors. I'm lowering the length to H2's maximum of 1048576 (about 1 MB), which keeps the entity mapping valid on H2 2.x.

```diff
diff --git a/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java b/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
--- a/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
+++ b/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
@@ -49,7 +49,7 @@ import org.hibernate.annotations.CacheConcurrencyStrategy;
 public class StoredData implements Serializable {
 
     private static final long serialVersionUID = -2584592064221812813L;
 
     @Id
     private Long id;
 
-    @Column(name = "stored_data", nullable = false, updatable = true, length = 10000000)
+    @Column(name = "stored_data", nullable = false, updatable = true, length = 1048576)
     private String data;
 
     @OneToOne(optional = false)
```