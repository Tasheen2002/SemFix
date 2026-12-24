The failure is a `Not a directory` error on a symlink that points to a directory outside the source tree. I need to see where plexus-archiver raises that message before I can decide on a fix.

READ_FILE: src/main/java/org/codehaus/plexus/archiver/AbstractArchiver.java