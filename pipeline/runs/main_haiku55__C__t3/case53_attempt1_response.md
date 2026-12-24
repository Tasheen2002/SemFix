The 3.3.0 failures all come from symlinks that point at directories, so I need to see how the archiver builds its file resource collections before choosing a fix.

READ_FILE: src/main/java/org/codehaus/plexus/archiver/AbstractArchiver.java