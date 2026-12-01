plugins {
    id("com.android.application")
    id("com.chaquo.python")
}

val repoRoot = rootProject.projectDir.parentFile
val webSource = File(repoRoot, "src/gauss_studio/static")
val engineSource = File(repoRoot, "src/gauss_studio/engine.py")
val initSource = File(repoRoot, "src/gauss_studio/__init__.py")

android {
    namespace = "com.gaussstudio.app"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.gaussstudio.app"
        minSdk = 24
        targetSdk = 34
        versionCode = 1
        versionName = "0.1.0"

        ndk {
            abiFilters += listOf("arm64-v8a", "armeabi-v7a", "x86_64")
        }
    }

    buildTypes {
        release {
            isMinifyEnabled = false
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
}

chaquopy {
    defaultConfig {
        version = "3.11"
        pip {
        }
    }
}

tasks.register<Sync>("syncWebAssets") {
    from(webSource) {
        include("index.html")
    }
    from(webSource) {
        exclude("index.html")
        into("static")
    }
    into(layout.projectDirectory.dir("src/main/assets"))
}

tasks.register<Copy>("syncPythonEngine") {
    from(engineSource) {
        into("gauss_studio")
    }
    from(initSource) {
        into("gauss_studio")
    }
    into(layout.projectDirectory.dir("src/main/python"))
}

tasks.named("preBuild") {
    dependsOn("syncWebAssets", "syncPythonEngine")
}

tasks.matching {
    it.name == "mergeDebugAssets" || it.name == "mergeReleaseAssets"
}.configureEach {
    dependsOn("syncWebAssets")
}

tasks.matching {
    it.name == "mergeDebugPythonSources" || it.name == "mergeReleasePythonSources"
}.configureEach {
    dependsOn("syncPythonEngine")
}

dependencies {
    implementation("androidx.webkit:webkit:1.12.1")
}
