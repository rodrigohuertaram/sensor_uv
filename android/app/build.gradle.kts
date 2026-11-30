import java.util.Properties

plugins {
    id("com.android.application")
    // The Flutter Gradle Plugin must be applied after the Android and Kotlin Gradle plugins.
    id("dev.flutter.flutter-gradle-plugin")
}

// Llave para firmar el APK (2026-11-30). Con la misma llave, cada APK nuevo se instala encima
// del anterior sin borrar los datos. Se toma de android/key.properties (en la computadora, fuera
// de git) o de variables de entorno (en GitHub Actions, desde los "secrets"). Si no hay llave,
// se firma con la llave de prueba (debug): funciona, pero para actualizar hay que desinstalar.
val llave = Properties().apply {
    val archivo = rootProject.file("key.properties")
    if (archivo.exists()) archivo.inputStream().use { load(it) }
    System.getenv("LLAVE_ARCHIVO")?.let { setProperty("storeFile", it) }
    System.getenv("LLAVE_CLAVE")?.let { setProperty("storePassword", it); setProperty("keyPassword", it) }
    System.getenv("LLAVE_ALIAS")?.let { setProperty("keyAlias", it) }
}
val hayLlave = llave.getProperty("storeFile")?.let { file(it).exists() } == true

android {
    namespace = "com.example.sensor_uv"
    compileSdk = flutter.compileSdkVersion
    ndkVersion = flutter.ndkVersion

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    defaultConfig {
        // Identificador de la app en el telefono (no cambiarlo: Android la veria como otra app)
        applicationId = "io.github.rodrigohuertaram.solarisshield"
        // You can update the following values to match your application needs.
        // For more information, see: https://flutter.dev/to/review-gradle-config.
        minSdk = flutter.minSdkVersion
        targetSdk = flutter.targetSdkVersion
        // Uses the version code from pubspec.yaml. When using split APKs, 1000 * ABI_VERSION
        // is added automatically by Flutter. (https://developer.android.com/studio/build/configure-apk-splits#configure-APK-versions)
        // You can force using the value of versionCode by specifying the `-P force-version-code-ignoring-abi=true`
        // flag during build.
        versionCode = flutter.versionCode
        versionName = flutter.versionName
    }

    signingConfigs {
        if (hayLlave) {
            create("solaris") {
                storeFile = file(llave.getProperty("storeFile"))
                storePassword = llave.getProperty("storePassword")
                keyAlias = llave.getProperty("keyAlias")
                keyPassword = llave.getProperty("keyPassword")
            }
        }
    }

    buildTypes {
        release {
            signingConfig = signingConfigs.getByName(if (hayLlave) "solaris" else "debug")
        }
    }
}

kotlin {
    compilerOptions {
        jvmTarget = org.jetbrains.kotlin.gradle.dsl.JvmTarget.JVM_17
    }
}

flutter {
    source = "../.."
}
