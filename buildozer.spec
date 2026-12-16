[app]

# Titulo e identificador
title = Calculadora
package.name = calculadora
package.domain = org.app

# Fuente y archivos incluidos
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json

# Version de tu app
version = 1.0.0

# Dependencias fijadas para evitar conflictos entre KivyMD 1.2 y Pillow
requirements = python3,kivy==2.3.0,kivymd==1.2.0,pillow==10.4.0

# Orientacion y pantalla
orientation = portrait
fullscreen = 0

# Configuracion de Android (SDK/NDK estables para python-for-android)
android.permissions = 
android.api = 34
android.minapi = 24
android.ndk = 25b
android.accept_sdk_license = True
android.archs = arm64-v8a,armeabi-v7a
android.allow_backup = True

# Formato de salida
android.release_artifact = apk
android.debug_artifact = apk

[buildozer]
log_level = 2
warn_on_root = 1
