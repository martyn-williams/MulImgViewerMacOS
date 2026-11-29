# Roadmap & Planned Improvements

Ideas and enhancements tracked for **MulImgViewerMacOS**:

## macOS-Specific Roadmap

- **Apple Developer ID Signing & Notarization:** Automate signed and notarized `.dmg` releases via GitHub Actions `macos-latest` (Apple Silicon) runners so users never see a Gatekeeper prompt on first launch.
- **Native Cocoa `NSVisualEffectView` Vibrancy:** Deepen macOS 27 Liquid Glass translucency with live behind-window blur materials on the toolbar and inspector panels.
- **Native Touch Bar / Trackpad Pinch-to-Zoom:** Bind Cocoa magnify gesture events directly to smooth canvas zoom scaling.
- **Quick Look & Finder Services:** Open selected Finder folders or image sets directly into `Parallel auto` mode via macOS Services.

## Shared Feature Ideas

- Saved input path collections and recent-session picker.
- In-app custom function manager with live reload.
- Dashed border style option for zoom boxes.
- Multi-project workspace management and streamlined export presets.

Have a suggestion or macOS-specific bug report? Open an issue at [martyn-williams/MulImgViewerMacOS](https://github.com/martyn-williams/MulImgViewerMacOS/issues).
