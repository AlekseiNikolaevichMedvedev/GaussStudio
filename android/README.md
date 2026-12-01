# Gauss Studio — Android APK

Офлайн-сборка приложения: нативный WebView + встроенный Python-движок через
Chaquopy. Сеть не нужна, разрешение `INTERNET` не запрашивается.

## Что внутри

- `app/src/main/java/com/gaussstudio/app/MainActivity.java` — WebView,
  `WebViewAssetLoader` и Java/JS-мост.
- `app/src/main/python/gauss_bridge.py` — JSON-мост к `engine.py`.
- `src/main/assets` и `src/main/python/gauss_studio` генерируются Gradle-задачами
  `syncWebAssets` / `syncPythonEngine` из основного проекта.
- `static/standalone.js` перехватывает `/api/*` внутри APK и направляет запросы
  в Python-мост. На обычном веб-сервере файл ничего не делает.

## Сборка

Нужны JDK 17 и Android SDK с `platforms;android-35` и `build-tools;35.0.0`.

```powershell
cd android
.\gradlew.bat assembleDebug
```

APK: `app/build/outputs/apk/debug/app-debug.apk`.

Установка на подключённый телефон:

```powershell
adb install -r app/build/outputs/apk/debug/app-debug.apk
```

APK собран debug-ключом и подходит для локальной установки. Для публикации
замените подпись на release-keystore.
