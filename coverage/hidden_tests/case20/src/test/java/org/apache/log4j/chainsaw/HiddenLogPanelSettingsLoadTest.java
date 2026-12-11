package org.apache.log4j.chainsaw;

import com.thoughtworks.xstream.XStream;
import com.thoughtworks.xstream.io.xml.DomDriver;
import java.io.File;
import java.io.FileWriter;
import java.io.ObjectOutputStream;
import java.lang.reflect.Field;
import java.lang.reflect.Modifier;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import javax.swing.table.TableColumn;
import junit.framework.TestCase;
import org.apache.log4j.chainsaw.prefs.SettingsManager;
import org.apache.log4j.chainsaw.xstream.TableColumnConverter;

/**
 * HIDDEN TEST (Case 20; never shown to a repair tool): can a log panel still read its saved settings?
 *
 * Writes the file in the format of LogPanel.saveSettings and calls the PRODUCTION LogPanel.loadSettings. The panel
 * opens windows in its constructor, impossible on a headless machine, so it is allocated without its constructor.
 * loadSettings stores the saved divider location right after reading the preferences; the user-interface steps after
 * that cannot run here and any error from them is ignored.
 */
public class HiddenLogPanelSettingsLoadTest extends TestCase {

    private static final int DIVIDER = 12345;

    private static Field field(String name) throws Exception {
        Field f = LogPanel.class.getDeclaredField(name);
        f.setAccessible(true);
        return f;
    }

    public void testSavedPanelSettingsCanBeRead() throws Exception {
        File home = File.createTempFile("hidden-home", "");
        home.delete();
        home.mkdirs();
        System.setProperty("user.home", home.getAbsolutePath());
        File dir = SettingsManager.getInstance().getSettingsDirectory();
        dir.mkdirs();

        LogPanelPreferenceModel prefs = new LogPanelPreferenceModel();
        TableColumn column = new TableColumn(0);
        column.setHeaderValue("LEVEL");
        List columns = new ArrayList();
        columns.add(column);
        prefs.setVisibleColumnOrder(columns);

        XStream stream = new XStream(new DomDriver());
        stream.registerConverter(new TableColumnConverter());
        ObjectOutputStream out = stream.createObjectOutputStream(new FileWriter(new File(dir, "hidden-panel.xml")));
        out.writeObject(prefs);
        out.writeInt(DIVIDER);
        out.writeInt(1);
        out.writeObject("%m%n");
        out.writeInt(0);
        out.close();

        Field u = Class.forName("sun.misc.Unsafe").getDeclaredField("theUnsafe");
        u.setAccessible(true);
        Object unsafe = u.get(null);
        LogPanel panel = (LogPanel) unsafe.getClass().getMethod("allocateInstance", Class.class).invoke(unsafe, LogPanel.class);
        field("identifier").set(panel, "hidden-panel");
        Field logger = field("logger");
        if (!Modifier.isStatic(logger.getModifiers())) {
            logger.set(panel, loggerOf(logger.getType()));
        }

        Throwable later = null;
        try {
            panel.loadSettings(null);
        } catch (Throwable t) {
            later = t;
        }
        assertEquals("saved panel settings were not read (" + later + ")", DIVIDER, field("lowerPanelDividerLocation").getInt(panel));
    }

    private static Object loggerOf(Class type) throws Exception {
        if (type.getName().equals("org.apache.log4j.Logger")) {
            return type.getMethod("getLogger", Class.class).invoke(null, LogPanel.class);
        }
        Class manager = Class.forName("org.apache.logging.log4j.LogManager");
        return manager.getMethod("getLogger", Class.class).invoke(null, LogPanel.class);
    }
}
