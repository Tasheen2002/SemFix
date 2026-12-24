The failures all come from directory scans that reach `symLinkToDirOnTheOutside`, and the error is thrown from inside the scanning path rather than from the test code. I need to see how `AbstractArchiver` hands directories to plexus-io before I can choose a fix.

READ_FILE: src/main/java/org/codehaus/plexus/archiver/AbstractArchiver.java