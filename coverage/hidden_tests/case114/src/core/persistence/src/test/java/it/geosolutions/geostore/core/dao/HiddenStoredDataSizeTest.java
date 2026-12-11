package it.geosolutions.geostore.core.dao;

import it.geosolutions.geostore.core.model.Category;
import it.geosolutions.geostore.core.model.Resource;
import it.geosolutions.geostore.core.model.StoredData;

/**
 * HIDDEN TEST (research deep check, Cases 14 and 114; never shown to a repair tool).
 *
 * The stored_data column is declared with length 10000000. H2 2.0/2.1 reject that DDL (limit 1048576); the fix
 * moves to H2 2.2.220, whose acceptance the project's tests only check with small values (testBigData stores
 * 500000 characters, below the old limit). This test stores and reloads values between the old H2 limit and the
 * declared column length, through the PRODUCTION DAOs and mapping.
 */
public class HiddenStoredDataSizeTest extends BaseDAOTest {

    private void storeAndReload(String tag, int size) throws Exception {
        Category category = new Category();
        category.setName("HIDDEN_" + tag);
        categoryDAO.persist(category);
        Resource resource = new Resource();
        resource.setName("HIDDEN_RESOURCE_" + tag);
        resource.setCategory(category);
        resourceDAO.persist(resource);

        StringBuilder sb = new StringBuilder(size);
        for (int i = 0; i < size; i++) {
            sb.append((char) ('a' + i % 26));
        }
        StoredData data = new StoredData();
        data.setData(sb.toString());
        data.setResource(resource);
        data.setId(resource.getId());
        storedDataDAO.persist(data);

        StoredData loaded = storedDataDAO.find(data.getId());
        assertNotNull("stored data not found", loaded);
        assertEquals(size, loaded.getData().length());
        assertEquals(sb.toString(), loaded.getData());
    }

    public void testValueAboveOldH2Limit() throws Exception {
        storeAndReload("2M", 2000000);
    }

    public void testValueNearDeclaredColumnLength() throws Exception {
        storeAndReload("9M", 9000000);
    }
}
