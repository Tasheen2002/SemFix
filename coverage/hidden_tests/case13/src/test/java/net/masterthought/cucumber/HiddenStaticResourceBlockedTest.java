package net.masterthought.cucumber;

import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertTrue;

import java.io.File;
import java.util.Collections;

import org.junit.Test;

/**
 * HIDDEN TEST (research deep check, Case 13; never shown to a repair tool).
 * copyResources() calls FileUtils.copyInputStreamToFile inside catch (IOException) only. If the target of a static
 * resource is an existing DIRECTORY, commons-io 2.7 throws IOException ("exists but is a directory") and 2.11 throws
 * IllegalArgumentException ("is not a file"). generateReports() catches every Exception and renders the error page,
 * so the observable result should be the same before and after the update: null result, error page written.
 */
public class HiddenStaticResourceBlockedTest {

    @Test public void blockedStaticResourceStillProducesTheErrorPage() throws Exception {
        File reportDir = new File("target", "hidden-" + System.nanoTime());
        Configuration configuration = new Configuration(reportDir, "hidden");
        File blocked = new File(reportDir, ReportBuilder.BASE_DIRECTORY + configuration.getDirectorySuffixWithSeparator()
                + File.separator + "css" + File.separator + "cucumber.css");
        assertTrue(blocked.mkdirs());                       // a directory where the CSS file must go

        Reportable result = new ReportBuilder(Collections.<String>emptyList(), configuration).generateReports();

        assertNull("the build must take the error path", result);
        File[] pages = new File(reportDir, ReportBuilder.BASE_DIRECTORY + configuration.getDirectorySuffixWithSeparator())
                .listFiles((d, n) -> n.endsWith(".html"));
        assertTrue("an error page must be written", pages != null && pages.length > 0);
    }
}
