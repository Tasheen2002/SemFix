The H2 2.x errors point at a column whose declared length is 10000000, which exceeds H2 2.x's varchar limit of 1048576, so table creation fails and `GS_STORED_DATA` never exists. I need the entity that maps that table to make a targeted change.

READ_FILE: src/core/model/src/main/java/it/geosolutions/geostore/core/model/StoredData.java