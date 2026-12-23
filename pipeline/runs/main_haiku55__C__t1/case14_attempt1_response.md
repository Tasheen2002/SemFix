The failure comes from H2 2.x enforcing a maximum precision of 1048576 for character and binary types. An entity or DDL mapping declares a length of 10000000 (likely `@Column(length = 10000000)` on the `GS_STORED_DATA` entity). H2 1.3 accepted that value, but H2 2.x rejects the `CREATE TABLE`, so the table is never created and later queries fail with "Table GS_STORED_DATA not found". I haven't seen the entity source, so the path and exact line below are my best guess. If the context doesn't match, the length value must be lowered to 1048576 in whichever file declares it.

```diff
diff --git a/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java b/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
--- a/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
+++ b/src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java
@@ -1,1 +1,1 @@
-    @Column(name = "data", length = 10000000)
+    @Column(name = "data", length = 1048576)
```