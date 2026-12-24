The H2 errors point at a column length that H2 2.x rejects (its maximum is 1048576) and the missing `GS_STORED_DATA` table that follows from the failed DDL. I need the entity that declares that column before I can write the patch.

READ_FILE: src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java