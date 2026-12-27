-dontwarn com.google.errorprone.annotations.**
-dontwarn javax.annotation.**
-dontwarn org.checkerframework.**
-dontwarn org.bouncycastle.**
-dontwarn org.conscrypt.**
-dontwarn org.openjsse.**
-keepattributes *Annotation*, InnerClasses
-keepclassmembers class io.github.kmmarin.tvbro.** { *** Companion; }
-keepclasseswithmembers class io.github.kmmarin.tvbro.** { kotlinx.serialization.KSerializer serializer(...); }
-keep,includedescriptorclasses class io.github.kmmarin.tvbro.**$$serializer { *; }
-keep class * extends com.google.crypto.tink.shaded.protobuf.GeneratedMessageLite { *; }
# jcifs-ng (SMB recordings): it references optional logging / JDK classes
-dontwarn jcifs.**
-dontwarn org.slf4j.**
-dontwarn javax.servlet.**
-keep class jcifs.** { *; }
# jcifs-ng asks the Bouncy Castle provider for MD4 (NTLM login) and AESCMAC (SMB3 signing). The provider finds these
# classes by name; without the rules R8 removes them and a login with a password fails.
-keep class org.bouncycastle.jcajce.provider.digest.MD4 { *; }
-keep class org.bouncycastle.jcajce.provider.digest.MD4$* { *; }
-keep class org.bouncycastle.jcajce.provider.symmetric.AES { *; }
-keep class org.bouncycastle.jcajce.provider.symmetric.AES$Mappings { *; }
-keep class org.bouncycastle.jcajce.provider.symmetric.AES$AESCMAC { *; }
# Release builds: no logcat output (stream URLs and provider names never reach the system log).
# Diagnostics stay available in Settings > About (in-memory Diag ring).
-assumenosideeffects class android.util.Log {
    public static int v(...);
    public static int d(...);
    public static int i(...);
}
# Rust core (UniFFI bindings): JNA finds the generated Structure / Callback classes and their fields by reflection
-keep class com.sun.jna.** { *; }
-keep class * implements com.sun.jna.** { *; }
-keep class io.github.kmmarin.tvbro.core.** { *; }
-dontwarn java.awt.**
