# GM only · offline media test

Run from the repository root on Windows with Python 3.12, PowerShell 7 and the existing LSLib 1.20.4 distribution under `.local/phase2/lslib/Packed/Tools`. The [generator](media.py) uses only the Python standard library. No game, editor, microphone, playback, samples or model are involved.

```powershell
python -B gm-only/check.py
python -B gm-only/media.py
```

Each run creates a fresh `.local/media/run-*/` containing `payload/`, `media.pak` and `readback/`. Keep the whole directory private. **Do not install this PAK.** It has two loose files, no add-on metadata, registered sound or campaign vignette. The directory builder in this Divine version silently skipped the hidden parent and reported success with an empty package. The test uses its bundled LSLib V13 writer with explicit file inputs. Divine lists the exact two paths and extracts them. The test compares every byte and reopens the WAV to compare its format and samples against fresh synthesis.

## Verified inputs

Both paths below are relative to `Public/VWStage01_a6f7bf50-11c4-46d8-b3e2-e3f2ffdd936b/Assets/` in the PAK. These are staging choices. The editor may assign different paths on export.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| `Sounds/VW-FX01.wav` | 76,844 | `d86f70db301049a752db2e14f5330b641387e906cf44c4e3689491e20dddf99d` |
| `Images/room-01.png` | 1,807,245 | `909d5e243a9fcdce3d1f41f56d3d94e13e763f4e87579e8a51b24cce0e5ee400` |

The original mechanical effect lasts 0.8 seconds. It combines filtered noise and damped impacts in 38,400 mono frames of 48 kHz signed 16-bit PCM. Peak magnitude was 16,000 with zero first and last samples. The 1440 × 1080 [original image](room-01.png) was copied unchanged. Two local builds produced identical 1,884,342-byte packages with SHA-256 `d894f24ea8aeb5f08ef9b60d86ce23f9c934aa22f230b077e652d6988051bc5e`.

## Native checks still required

1. Use the DE editor to create a [Sound Resource from the external WAV](https://docs.larian.com/Definitive_Edition#Sound_Modding) in a disposable GM add-on. Save, reopen and check that the GUID resolves to the intended asset after local publishing. The official guide documents WAV support without specifying this exact PCM configuration. A filename alone cannot replace a resource GUID.
2. Use [CharacterPlayHUDSoundResource](https://docs.larian.com/Osiris/API/CharacterPlayHUDSoundResource) with that GUID and one controlled adventurer. Compare [PlaySoundResource](https://docs.larian.com/Osiris/API/PlaySoundResource) separately. Both names exist in the installed DE story header. Verify actual playback, recipient isolation, mute behavior, reload and repeat suppression on clients. Do not infer spatial behavior from the second call's name.
3. In a disposable campaign, open [Vignettes](https://docs.larian.com/Vignettes), right-click the image, choose **Change Image → Browse** and select the extracted PNG. Inspect the crop and save the vignette. Reopen it and verify the intended player's view in an isolated session. The documented physical image importer has not been shown to resolve a PAK path directly. The image supplies no terrain or collision.

## Saved GM illustration

In solo preparation, two loose PNGs survived a save but did not appear as selectable illustrations. Use the Browse step above with [the original still](cards/first.png). Select the newly imported tile, choose **OK**, enter `VW 01` in the right text field and use **Save Campaign**. Both the image and caption appeared in the GM view. Review the washed-out appearance on a player client before approving the grade.

Add `Vignettes.lsf` and the `Vignettes/Illustrations` subtree to the private [bound scene capture](native.md#package-bind-and-verify). Keep the relative paths. Run this check only for the diagnostic page.

```powershell
./test/preparation.ps1 -CapturePath $capture -ToolsPath $tools -Scene -Illustration
```

Exactly one page referenced `first.png` with an empty image module and the expected text. The saved illustration and its copy under `Previews` each matched all 1,613,747 bytes of the original by SHA-256. Replacing just the preview in a detached copy failed validation. This tests native import and saved metadata on the GM. It leaves the player view, sound resource and live delivery checks open.
