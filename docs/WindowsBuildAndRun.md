# Thinking Space: Windows 빌드 및 실행

이 문서는 아래에 명시한 과거 커밋의 Windows 빌드·실행 기록이다. 명령과
환경은 당시 상태를 보존하며 현재 소스나 현재 검증 결과로 간주하지 않는다.

Qt Core/Gui/Widgets를 사용하는 네이티브 앱 scaffold이다. 현재 workspace SDK를 직접 소비하지 않는다.

검증 기록 갱신: `2026-10-19T22:13:55+09:00`. 소스 기준 commit: `cea78efb62824576e8187fa0ce7dea1463a83d3a`.

## 현재 검증 상태

최초 설치본 시작 검사에서 15초 전에 종료하였다. 종료 코드는 `3221226505` (`0xC0000409`)이다. 같은 설치본의 별도 재검사에서는 offscreen 모드로 15초간 유지되었다. 최초 실패 기록은 유지하며 안정적인 전체 실행 성공으로 승격하지 않는다.

## 이 프로젝트의 의존성과 실행 범위

필수 workspace SDK의 선행 설치는 없다.

- Qt 6.8.3 MSVC x64의 Core/Gui/Widgets가 필요하다. Qt Quick 모듈을 요구하지 않는다.
- 현재 소스 CMake의 언어 표준은 C++20이다. MSVC ABI와 Qt kit를 일치시킨다.

프로젝트별 Windows 조건은 다음과 같다.

- CTest가 등록되어 있지 않다. 설치한 실행 파일의 15초 시작 유지 검사를 수행하며 완전한 대화형 기능 검증으로 간주하지 않는다.
- 현재 CMake에는 Windows install rule이 없다. 아래 배치 단계에서 실행 파일과 Qt runtime을 한 bin 디렉터리에 준비한다.

## 환경 준비

PowerShell에서 이 프로젝트 루트로 이동한 뒤 순서대로 실행한다. workspace 배치는 `Workspace/SDK/<이름>` 또는 `Workspace/Product/<이름>`을 전제로 한다.

검증 도구는 MSVC 19.51 x64, Windows SDK 10.0.28000, CMake 4.4.4, Ninja 1.13.2이다. 개발 shell은 빌드 재현을 위해 Python 3.14.8을 선택하며 시스템 기본 Python 3.15.0과 구분한다.

```powershell
$ErrorActionPreference = 'Stop'
$project = (Get-Location).Path
$workspace = (Resolve-Path -LiteralPath '../..').Path
. (Join-Path $workspace 'Tools/Enter-DevEnvironment.ps1')
Set-Location -LiteralPath $project
$python = (Join-Path $workspace 'Tools/Python314/tools/python.exe').Replace('\', '/')
$toolchain = (Join-Path $workspace 'Tools/vcpkg/scripts/buildsystems/vcpkg.cmake').Replace('\', '/')
$msvcInclude = (Join-Path $workspace 'Tools/WindowsMsvcPrefix.cmake').Replace('\', '/')
$prefix = (Join-Path $env:USERPROFILE '.local/Product/Thinking Space').Replace('\', '/')
```

`Enter-DevEnvironment.ps1`은 Qt MSVC kit, vcpkg, 설치된 SDK의 검색 경로와 UTF-8 설정을 준비한다. `CMAKE_PREFIX_PATH`의 디렉터리 존재만으로 의존성 검증을 대신하지 않는다. 선행 SDK의 실행 검사와 설치를 먼저 완료해야 한다.

## 구성과 빌드

```powershell
$configure = @(
    '-S', '.', '-B', 'build', '-G', 'Ninja'
    '-DCMAKE_BUILD_TYPE=Release'
    '-DCMAKE_C_COMPILER=cl.exe'
    '-DCMAKE_CXX_COMPILER=cl.exe'
    "-DCMAKE_INSTALL_PREFIX=$prefix"
    "-DCMAKE_PREFIX_PATH=$env:CMAKE_PREFIX_PATH"
    "-DCMAKE_TOOLCHAIN_FILE=$toolchain"
    '-DVCPKG_TARGET_TRIPLET=x64-windows'
    "-DCMAKE_PROJECT_INCLUDE=$msvcInclude"
    "-DPython3_EXECUTABLE=$python"
    "-DPython_EXECUTABLE=$python"
    '-DQt6_DIR=C:/Qt/6.8.3/msvc2022_64/lib/cmake/Qt6'
    '-DBUILD_TESTING=ON'
)
& cmake @configure
if ($LASTEXITCODE -ne 0) { throw 'CMake 구성 실패' }
& $python (Join-Path $workspace 'Tools/Configure-WindowsNinja.py') (Join-Path $project 'build')
if ($LASTEXITCODE -ne 0) { throw 'Ninja MSVC 의존성 설정 실패' }
cmake --build build --config Release --parallel 4
if ($LASTEXITCODE -ne 0) { throw '빌드 실패' }
```

모든 생성 파일은 이 프로젝트의 `build/` 아래에 둔다. 기존 캐시가 다른 compiler 또는 generator를 사용한다면 같은 구성 인수에 `--fresh`를 추가하여 다시 구성한다. MSVC 키트와 MinGW 또는 Debug/Release 라이브러리를 혼합하지 않는다.

`WindowsMsvcPrefix.cmake`와 `Configure-WindowsNinja.py`는 MSVC include 출력 언어를 Ninja에 맞추고 UTF-8 실행 manifest를 적용한다. 빌드 병렬도는 4로 제한하며 실행 검사는 직렬로 수행한다.

## 실행과 확인

배포 위치의 주 실행 파일이 offscreen 모드에서 15초 동안 유지되는지 확인한다.

```powershell
$dllDirectories = @(Get-ChildItem -LiteralPath build -Recurse -Filter '*.dll' -File |
    Select-Object -ExpandProperty DirectoryName | Sort-Object -Unique)
$env:PATH = (@($dllDirectories) + @($env:PATH)) -join ';'
$env:QSG_RENDER_LOOP = 'basic'
& .\build\Thinking_Space.exe
```

이 프로젝트에는 등록된 CTest가 없다. 앱 창을 닫아 실행을 종료한 뒤 아래 배치와 시작 검사를 진행한다.

현재 제품에 Windows install rule이 없으므로 실행 파일과 Qt 배포 파일을 명시적으로 배치한다. 이 작업은 현재 프로젝트의 일반 실행·종료를 확인한 다음 수행한다.

```powershell
$bin = Join-Path $prefix 'bin'
New-Item -ItemType Directory -Path $bin -Force | Out-Null
Copy-Item -LiteralPath ./build/Thinking_Space.exe -Destination $bin -Force
& 'C:/Qt/6.8.3/msvc2022_64/bin/windeployqt.exe' --release --compiler-runtime --no-translations (Join-Path $bin 'Thinking_Space.exe')
if ($LASTEXITCODE -ne 0) { throw 'Qt runtime 배치 실패' }
& (Join-Path $bin 'Thinking_Space.exe')
```

설치 위치의 실행 파일을 아래처럼 15초간 검사할 수 있다. 자동 검사는 자신이 시작한 프로세스만 종료한다.

```powershell
$env:QT_QPA_PLATFORM = 'offscreen'
$process = Start-Process -FilePath (Join-Path $bin 'Thinking_Space.exe') -WorkingDirectory $bin -WindowStyle Hidden -PassThru
try {
    if ($process.WaitForExit(15000)) {
        throw "15초 시작 검사 중 조기 종료: $($process.ExitCode)"
    }
    '시작 검사 통과: 15초 유지'
} finally {
    if (-not $process.HasExited) { Stop-Process -Id $process.Id -Force }
    Remove-Item Env:QT_QPA_PLATFORM -ErrorAction SilentlyContinue
}
```

15초 프로세스 유지 검사는 전체 기능·화면 검증을 대신하지 않는다.

## 검증 근거

- 빌드 정의: [CMakeLists.txt](../CMakeLists.txt)와 프로젝트 테스트 등록이다.
- 이번 실행 결과: [runtime-verification.json](../../../build/maintenance/20261019-215501-windows-guides/runtime-verification.json)이다.
- 프로젝트별 실행 로그와 JUnit은 같은 검증 디렉터리에 보관한다. 로그의 종료 코드, 실패·skip 목록과 실제 실행 범위를 함께 확인한다.

---
수정: Codex (GPT-6) · 2026-12-13 21:31 KST · 보존된 Windows 기록의 적용 시점을 명시

## 작성·변경 기록

- 변경: Codex | 2026-12-13T21:31:43+09:00 | 기존 Windows 검증 기록을 과거 이력으로 명시한다.
