package org.apache.log4j.chainsaw.prefs;

import java.io.File;
import java.util.Properties;
import junit.framework.TestCase;
import org.apache.log4j.chainsaw.ApplicationPreferenceModel;
import org.apache.log4j.chainsaw.ApplicationPreferenceModelSaver;

/**
 * HIDDEN TEST (research deep check, Case 20; never shown to a repair tool).
 * Saves the application settings with the PRODUCTION save methods and loads them back with
 * the PRODUCTION load methods, in a temporary settings directory (user.home is redirected). XStream 1.4.18+
 * rejects types that are not explicitly allowed; both loaders then catch the error and DELETE the settings file.
 */
public class HiddenSettingsRoundTripTest extends TestCase {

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

    public void testApplicationSettingsSurviveSaveAndLoad() throws Exception {
        ApplicationPreferenceModel saved = new ApplicationPreferenceModel();
        saved.setIdentifierExpression("hidden-test-expression");
        new ApplicationPreferenceModelSaver(saved).saveSettings(new SaveSettingsEvent(this, settingsDir));
        File file = new File(settingsDir, "chainsaw.settings.xml");
        assertTrue("settings file was written", file.exists());

        ApplicationPreferenceModel loaded = new ApplicationPreferenceModel();
        new ApplicationPreferenceModelSaver(loaded).loadSettings(new LoadSettingsEvent(this, new Properties()));

        assertTrue("the application deleted its own settings file while loading it", file.exists());
        assertEquals("hidden-test-expression", loaded.getIdentifierExpression());
    }
}
