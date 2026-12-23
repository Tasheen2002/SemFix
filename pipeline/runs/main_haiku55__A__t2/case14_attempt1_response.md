The provided files don't include the entity mapping, so I can't verify the exact hunk. The first error says a column's declared precision is 10000000, which H2 2.x rejects because its maximum is 1048576. H2 1.3 accepted it. The `GS_STORED_DATA not found` error is a knock-on effect: the table's DDL fails, so the table is never created. I'm guessing that the offending column is `data` on `StoredData` in the model module, and the patch below lowers that length to the H2 2.x maximum. If the real column is declared differently, the hunk won't apply and the mapping needs to be located first. Lowering the length also truncates any value over 1 MB, so a `@Lob` mapping may be the better long-term fix.

```diff
diff --git a/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java b/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
--- a/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
+++ b/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
@@ -40,7 +40,7 @@
     @Id
     private Long id;
 
-    @Column(name = "data", length = 10000000)
+    @Column(name = "data", length = 1048576)
     private String data;
 
```