The failure is an H2 2.x schema-creation error: a column length of `10000000` exceeds H2 2.x's maximum precision of `1048576`, so the table is never created and later queries fail with "Table GS_STORED_DATA not found". I need to find the entity that declares that length before I can patch it.

READ_FILE: src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java