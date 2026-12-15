[app]
android.build_tools_version = 34.0.0
android.api = 34
title = Leon YTDW
package.name = leonytdw
package.domain = org.akbar
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
version = 1.0
requirements = python3==3.11.11,hostpython3==3.11.11,kivy==2.3.1,pyjnius==1.8.0,yt-dlp,requests,urllib3,certifi,idna,charset-normalizer==3.3.2
icon.filename = %(source.dir)s/logo.png
orientation = portrait
fullscreen = 0
android.permissions = INTERNET,READ_EXTERNAL_STORAGE,WRITE_EXTERNAL_STORAGE,MANAGE_EXTERNAL_STORAGE

android.minapi = 24
android.ndk = 28c
android.accept_sdk_license = True
android.archs = arm64-v8a
android.allow_backup = True
android.debug_artifact = apk
p4a.fork = kivy
p4a.branch = develop

[buildozer]
log_level = 2
warn_on_root = 0
