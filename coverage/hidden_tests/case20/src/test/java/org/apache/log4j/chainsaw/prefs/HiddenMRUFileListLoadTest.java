package org.apache.log4j.chainsaw.prefs;

import com.thoughtworks.xstream.XStream;
import com.thoughtworks.xstream.io.xml.DomDriver;
import java.net.URL;
import junit.framework.TestCase;

/**
 * HIDDEN TEST (research deep check, Case 20; never shown to a repair tool).
 * Saves the most-recently-used file list exactly as MRUFileListPreferenceSaver.saveSettings does
 * (new XStream(new DomDriver()).toXML(...)) and loads it back with the PRODUCTION loader
 * MRUFileList.loadLog4jMRUListFromXML. XStream 1.4.18+ rejects types that are not explicitly allowed.
 */
public class HiddenMRUFileListLoadTest extends TestCase {

    public void testSavedMruListCanBeLoadedByTheApplication() throws Exception {
        URL logFile = new URL("file:/tmp/hidden-test.log");
        MRUFileList.log4jMRU().opened(logFile);
        String xml = new XStream(new DomDriver()).toXML(MRUFileList.log4jMRU());

        MRUFileList.loadLog4jMRUListFromXML(xml);

        assertEquals(logFile, MRUFileList.log4jMRU().getMRUList().get(0));
    }
}
