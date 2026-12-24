The build error comes from `DefaultArchiverManager.getResourceCollection`, which references `PlexusIoResourceCollection.ROLE`. That constant is no longer available on the interface in plexus-io 3.3.0. The component role is the interface's fully qualified name, so the fix uses `PlexusIoResourceCollection.class.getName()`, which resolves the same lookup key without relying on the removed constant. I couldn't inspect the plexus-io 3.3.0 symlink handling behind the "Not a directory" errors, so this patch addresses the compile failure that blocks the test run. The symlink failures may need a separate change.

```diff
diff --git a/src/main/java/org/codehaus/plexus/archiver/manager/DefaultArchiverManager.java b/src/main/java/org/codehaus/plexus/archiver/manager/DefaultArchiverManager.java
--- a/src/main/java/org/codehaus/plexus/archiver/manager/DefaultArchiverManager.java
+++ b/src/main/java/org/codehaus/plexus/archiver/manager/DefaultArchiverManager.java
@@ -84,4 +84,4 @@
         try
         {
-            return (PlexusIoResourceCollection) container.lookup( PlexusIoResourceCollection.ROLE,
+            return (PlexusIoResourceCollection) container.lookup( PlexusIoResourceCollection.class.getName(),
                                                                   resourceCollectionName );
```