The failure comes from `slf4j-mock` 2.2.0, which is an SLF4J 1.x binding (`StaticLoggerBinder`). SLF4J 2.0.0 ignores it and falls back to `NOPLogger`. The slf4j-mock Mockito engine then casts that logger to `ProxyMock` and fails. This fix removes the test-only `slf4j-mock` dependency and uses plain Mockito mocks for `Logger`. `slf4j-api` stays at 2.0.0. In `SignMojoTest` the logger is never interacted with, so `@Spy` becomes `@Mock`. `EnvironmentTest` already uses `@Mock Logger`, so it needs no change.

```diff
diff --git a/pom.xml b/pom.xml
--- a/pom.xml
+++ b/pom.xml
@@ -183,11 +183,6 @@
                 <version>${mockito.version}</version>
             </dependency>
-            <dependency>
-                <groupId>org.simplify4u</groupId>
-                <artifactId>slf4j-mock</artifactId>
-                <version>2.2.0</version>
-            </dependency>
 
             <!-- dependency coverage -->
@@ -300,10 +295,6 @@
         <dependency>
             <groupId>org.mockito</groupId>
             <artifactId>mockito-junit-jupiter</artifactId>
             <scope>test</scope>
         </dependency>
-        <dependency>
-            <groupId>org.simplify4u</groupId>
-            <artifactId>slf4j-mock</artifactId>
-            <scope>test</scope>
-        </dependency>
     </dependencies>
diff --git a/src/test/java/org/simplify4u/plugins/sign/SignMojoTest.java b/src/test/java/org/simplify4u/plugins/sign/SignMojoTest.java
--- a/src/test/java/org/simplify4u/plugins/sign/SignMojoTest.java
+++ b/src/test/java/org/simplify4u/plugins/sign/SignMojoTest.java
@@ -36,6 +36,5 @@
 import org.mockito.InjectMocks;
 import org.mockito.Mock;
-import org.mockito.Spy;
 import org.mockito.junit.jupiter.MockitoExtension;
 import org.simplify4u.plugins.sign.openpgp.PGPKeyInfo;
 import org.slf4j.Logger;
@@ -58,7 +57,7 @@
     @Mock
     private KeyInfoFactory keyInfoFactory;
 
-    @Spy
+    @Mock
     private Logger logger;
 
     @InjectMocks
```