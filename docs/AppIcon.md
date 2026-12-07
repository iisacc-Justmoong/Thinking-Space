# macOS application icon review

The icon review uses `resources/AppIcon-Vector.svg`, the vector traced from the
original `resources/AppIcon.png`. The original and the Illustrator comparison
document remain design references. A macOS `.icns` asset is generated from the
vector into `resources/AppIcon.icns` and contains the standard icon sizes through
1024 pixels.

The Thinking Space bundle declares `AppIcon.icns` as its icon. During a local
build the bundle links to the asset in `resources/`; the icon is not a separately
maintained file in the build tree. A distribution workflow must package the
actual icon file rather than rely on the development link.

`THINKING_SPACE_ICON_PREVIEW_ONLY=ON` builds a minimal iiGUI application host
for inspecting the icon in the macOS Dock. It has no product views or features;
it does not replace the existing application source. Its preview bundle has a
distinct identifier and output name so it does not overwrite a product build.
Run it only when an interactive icon review has been requested.

The bundle and icon contracts are verified automatically without launching the
application. The visual result in the Dock is a separate, manual observation.

## Build and check the macOS review host

From the project root, prepare a local iiSDKBuilder manifest. The example uses
the workspace SDK checkout and installed iiGUI and Vulkan packages under the
current user's home directory:

```sh
mkdir -p resources/.state
python3 - <<'PY'
import json
from pathlib import Path

project = Path.cwd()
manifest = {
    "schema": 1,
    "app": {
        "name": "ThinkingSpaceIconReview",
        "source": str(project),
        "targets": ["Thinking_Space"],
        "cache": {
            "THINKING_SPACE_ICON_PREVIEW_ONLY": "ON",
            "BUILD_TESTING": "ON",
            "IISDKBUILDER_PACKAGE": "OFF",
        },
    },
    "sdkRoot": str((project / "../../SDK").resolve()),
    "kits": [{
        "id": "macos-icon-review",
        "platform": "macos",
        "prefixes": [
            str(Path.home() / ".local/SDK/iiGUI"),
            str(Path.home() / ".local/SDK/Vulkan"),
        ],
    }],
    "configuration": "Release",
    "jobs": 2,
    "parallelKits": 1,
    "timeoutSeconds": 1800,
}
(project / "resources/.state/icon-preview-manifest.json").write_text(
    json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
)
PY
../../SDK/iiSDKBuilder/build/iisdk-builder build \
  --manifest resources/.state/icon-preview-manifest.json --platform host
ctest --test-dir build/iiSDKBuilder/kits/macos-icon-review/Release/app/isolated/build \
  --output-on-failure --no-tests=error
```

The resulting development app is `build/Thinking_Space_IconPreview.app`. Its
icon and linked runtime dependencies remain in their workspace locations, so
the app is for local review rather than redistribution. The existing Qt
product bundle must be rebuilt separately to pick up its shared icon setting.
