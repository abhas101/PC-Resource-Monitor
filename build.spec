# PyInstaller configuration for Windows x64.
hiddenimports = ['pynvml']
a = Analysis(['run.py'], pathex=[], binaries=[], datas=[], hiddenimports=hiddenimports,
             hookspath=['hooks'], hooksconfig={}, runtime_hooks=[],
             excludes=['tkinter', 'scipy', 'pytest', 'torch', 'OpenGL'], noarchive=False)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], name='PCResourceMonitor',
          debug=False, bootloader_ignore_signals=False, strip=False, upx=True,
          console=False, disable_windowed_traceback=False, version='version_info.txt',
          icon='app/assets/icons/app.ico', exclude_binaries=True)
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=True, name='PCResourceMonitor')
