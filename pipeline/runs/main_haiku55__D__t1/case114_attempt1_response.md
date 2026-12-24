The error points at a column declared with a length of 10000000, which H2 2.x rejects. I need the entity that maps `GS_STORED_DATA` to confirm the exact annotation before patching.

READ_FILE: src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java