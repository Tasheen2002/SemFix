package org.apache.log4j.chainsaw;

import java.io.File;
import junit.framework.TestCase;
import org.apache.log4j.chainsaw.prefs.SettingsManager;

/** HIDDEN TEST (Case 20; never shown to a repair tool): tab settings, saved and loaded by the PRODUCTION code. */
public class HiddenTabSettingsRoundTripTest extends TestCase {

    private File settingsDir;

    protected void setUp() throws Exception {
        System.setProperty("java.awt.headless", "true");
        File home = File.createTempFile("hidden-home", "");
        home.delete();
        home.mkdirs();
        System.setProperty("user.home", home.getAbsolutePath());
        settingsDir = SettingsManager.getInstance().getSettingsDirectory();
        settingsDir.mkdirs();
    }

    public void testTabSettingsSurviveSaveAndLoad() throws Exception {
        new ChainsawTabbedPane().saveSettings(null);
        File file = new File(settingsDir, "tab-settings.xml");
        assertTrue("tab settings file was written", file.exists());

        ChainsawTabbedPane pane = new ChainsawTabbedPane();
        pane.loadSettings(null);

        assertTrue("the application deleted its own tab settings file while loading it", file.exists());
        assertNotNull("tab settings were not loaded", pane.tabSetting);
    }
}
