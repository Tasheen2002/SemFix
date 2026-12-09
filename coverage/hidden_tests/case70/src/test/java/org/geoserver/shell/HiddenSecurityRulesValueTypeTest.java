package org.geoserver.shell;

import org.glassfish.grizzly.http.util.HttpStatus;
import org.junit.Test;

import static com.xebialabs.restito.builder.stub.StubHttp.whenHttp;
import static com.xebialabs.restito.semantics.Action.status;
import static com.xebialabs.restito.semantics.Action.stringContent;
import static com.xebialabs.restito.semantics.Condition.get;
import static org.junit.Assert.assertTrue;

/**
 * HIDDEN TEST (research deep check, Case 70; never shown to a repair tool).
 * The ACL rule commands print every value with getString(key). org.json 20230227 throws for a value that is not a
 * JSON string. The project's own fixture (acl_layers.json) only has string values, so this test uses a NON-STRING
 * value (a JSON array). This input is NOT documented as something the GeoServer REST API sends: a failure here shows
 * the fix is incomplete for such input only.
 */
public class HiddenSecurityRulesValueTypeTest extends BaseTest {

    @Test public void layerRulesWithNonStringValue() throws Exception {
        String url = "/geoserver/rest/security/acl/layers.json";
        whenHttp(server).match(get(url)).then(stringContent("{\"*.*.r\": [\"ROLE_1\", \"ROLE_2\"]}"), status(HttpStatus.OK_200));
        SecurityCommands commands = new SecurityCommands();
        commands.setGeoserver(new Geoserver("http://00.0.0.0:8888/geoserver", "admin", "geoserver"));
        String result = commands.getAclLayerRules();
        assertTrue(result, result.contains("*.*.r = "));
        assertTrue(result, result.contains("ROLE_1"));
    }
}
