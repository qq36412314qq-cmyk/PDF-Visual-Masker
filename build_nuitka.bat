@echo off
REM Nuitka 打包脚本
REM 使用 Nuitka 将 Python 编译为原生可执行文件

echo ========================================
echo PDF Visual Masker - Nuitka 打包
echo ========================================
echo.

REM 检查是否已安装 Nuitka
python -c "import nuitka" 2>nul
if %errorlevel% neq 0 (
    echo 正在安装 Nuitka...
    pip install nuitka ordered-set zstandard
    echo.
)

echo 开始使用 Nuitka 打包...
echo 注意：首次打包可能需要较长时间

python -m nuitka ^
    --standalone ^
    --onefile ^
    --plugin-enable=pyqt6 ^
    --windows-disable-console ^
    --include-data-dir=resources=resources ^
    --include-data-dir=ui=ui ^
    --include-data-dir=app=app ^
    --include-module=platformdirs ^
    --include-module=importlib_metadata ^
    --include-module=zipp ^
    --follow-imports ^
    --remove-output ^
    --output-dir=nuitka_dist ^
    main.py

echo.
if %errorlevel% equ 0 (
    echo 打包成功！
    echo 可执行文件位置：nuitka_dist\main.exe
) else (
    echo 打包失败！
)
echo.
pause
