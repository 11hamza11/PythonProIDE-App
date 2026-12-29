[app]
title = Python Pro IDE
package.name = pythonproide
package.domain = org.pythonpro
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
icon.filename = %(source.dir)s/icon.png
version = 1.0.0

requirements = python3,kivy==2.3.0,numpy,pillow,requests,urllib3,certifi,idna,charset-normalizer,pygments

orientation = portrait
fullscreen = 0

android.permissions = INTERNET,READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE
android.api = 33
android.minapi = 24
android.ndk = 25b
android.archs = arm64-v8a
android.allow_backup = True
android.accept_sdk_license = True

[buildozer]
log_level = 2
warn_on_root = 1
