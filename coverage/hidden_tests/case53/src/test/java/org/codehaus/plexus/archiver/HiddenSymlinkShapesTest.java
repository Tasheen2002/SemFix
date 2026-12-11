package org.codehaus.plexus.archiver;

import java.io.File;
import java.io.FileInputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import org.apache.commons.compress.archivers.tar.TarArchiveEntry;
import org.apache.commons.compress.archivers.tar.TarArchiveInputStream;
import org.codehaus.plexus.PlexusTestCase;
import org.codehaus.plexus.archiver.tar.TarArchiver;
import org.codehaus.plexus.archiver.tar.TarLongFileMode;

/**
 * HIDDEN TEST (research deep check, Case 53; never shown to a repair tool).
 *
 * plexus-io 3.3.0 stopped reporting a symlink to a directory as a directory; the fix moves to plexus-io 3.3.1. The
 * project's tests use one fixed symlink tree. This DIFFERENTIAL test builds symlink shapes those tests do not use
 * (a chain link -> link -> directory, an absolute link to a directory, a link inside a linked directory, a dangling
 * link), archives the tree with the PRODUCTION TarArchiver and prints every archive entry (name, type, link target).
 * It asserts nothing; the runner compares PRE (old plexus-io) with BREAKING and FIXED.
 */
public class HiddenSymlinkShapesTest extends PlexusTestCase {

    public void testArchiveOfUnusualSymlinkShapes() throws Exception {
        Path base = Files.createTempDirectory("hidden-symlinks");
        Path outside = Files.createDirectories(base.resolve("outsideDir"));
        Files.write(outside.resolve("inside.txt"), "x".getBytes("UTF-8"));
        Path src = Files.createDirectories(base.resolve("src"));
        Path realDir = Files.createDirectories(src.resolve("realDir"));
        Files.write(realDir.resolve("file.txt"), "y".getBytes("UTF-8"));
        Files.createSymbolicLink(src.resolve("linkToReal"), src.relativize(realDir));
        Files.createSymbolicLink(src.resolve("chainLink"), src.relativize(src.resolve("linkToReal")));
        Files.createSymbolicLink(src.resolve("absoluteLinkToOutside"), outside.toAbsolutePath());
        Files.createSymbolicLink(realDir.resolve("nestedLinkToOutside"), realDir.relativize(outside));
        Files.createSymbolicLink(src.resolve("dangling"), src.relativize(src.resolve("doesNotExist")));

        File archive = base.resolve("out.tar").toFile();
        String outcome;
        List<String> entries = new ArrayList<String>();
        try {
            TarArchiver archiver = (TarArchiver) lookup(Archiver.ROLE, "tar");
            archiver.setLongfile(TarLongFileMode.posix);
            archiver.addDirectory(src.toFile());
            archiver.setDestFile(archive);
            archiver.createArchive();
            outcome = "CREATED";
            try (TarArchiveInputStream in = new TarArchiveInputStream(new FileInputStream(archive))) {
                TarArchiveEntry e;
                while ((e = in.getNextTarEntry()) != null) {
                    String type = e.isSymbolicLink() ? "symlink->" + e.getLinkName() : e.isDirectory() ? "dir" : "file";
                    entries.add((e.getName() + " [" + type + "]").replace(base.toString(), "<base>"));
                }
            }
        } catch (Exception e) {
            String msg = String.valueOf(e.getMessage()).replace(base.toString(), "<base>");
            outcome = "FAILED: " + e.getClass().getSimpleName() + ": " + msg;
        }
        Collections.sort(entries);
        System.out.println("HIDDEN_OUT|0|" + outcome + "|");
        for (int i = 0; i < entries.size(); i++) {
            System.out.println("HIDDEN_OUT|" + (i + 1) + "|" + entries.get(i) + "|");
        }
    }
}
