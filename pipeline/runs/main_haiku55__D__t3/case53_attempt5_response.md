The compile error comes from `DefaultArchiverManager.getResourceCollection`, which looks up `PlexusIoResourceCollection.ROLE`. That constant isn't available in plexus-io 3.3.0. I replace it with `PlexusIoResourceCollection.class.getName()`, which is the same role string the component is registered under. This keeps the dependency at 3.3.0 and removes the compile failure.

This patch does not address the symlink failures ("Not a directory: ...symLinkToDirOnTheOutside"). I haven't seen the code path that produces them, so I can't yet say what changed in plexus-io's symlink handling. Those tests may still fail after this change.

```diff
diff --git a/src/main/java/org/codehaus/plexus/archiver/manager/DefaultArchiverManager.java b/src/main/java/org/codehaus/plexus/archiver/manager/DefaultArchiverManager.java
--- a/src/main/java/org/codehaus/plexus/archiver/manager/DefaultArchiverManager.java
+++ b/src/main/java/org/codehaus/plexus/archiver/manager/DefaultArchiverManager.java
@@ -78,4 +78,4 @@
         try
         {
-            return (PlexusIoResourceCollection) container.lookup( PlexusIoResourceCollection.ROLE,
+            return (PlexusIoResourceCollection) container.lookup( PlexusIoResourceCollection.class.getName(),
                                                                   resourceCollectionName );
```