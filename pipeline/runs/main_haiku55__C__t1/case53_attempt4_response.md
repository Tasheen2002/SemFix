I can't produce a reliable patch from the context I have, so I'm not giving a diff.

The last build failed to compile: `DefaultArchiverManager.java` line 89 references `PlexusIoResourceCollection.ROLE`, and that symbol isn't present in the plexus-io version being compiled against. I don't have that file's contents, so I can't write a hunk whose context lines match. I also haven't identified the source of the `Not a directory: ...symLinkToDirOnTheOutside` errors. They likely come from how plexus-io 3.3.0 resolves symlinks during file scanning, but I haven't confirmed that.

To produce a valid fix, I need to see:
1. `src/main/java/org/codehaus/plexus/archiver/manager/DefaultArchiverManager.java`, to fix the `ROLE` reference.
2. The code that throws `Not a directory`. It's probably in the plexus-io resource collection or the archiver's file-set handling, and I need the exact lines to see how symlinked directories are handled.