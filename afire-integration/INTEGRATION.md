# Afire engine integration

**Production standard:** Deploy only **validated** 1× atlases and tilesets into Afire.
Regenerate from `build.py` when art changes — do not patch PNGs in `assets/sprites/`.

C++ sources live in the Afire repo (not duplicated here). Names below match typical
Afire demo symbols (`AfirePix*`); rename there separately if desired:

| File | Role |
|------|------|
| `include/afire/demo/AfirePixAtlasLoad.hpp` | Parse `*.afire-atlas.json`, load PNG, apply clips |
| `src/afire/demo/AfirePixAtlasLoad.cpp` | Implementation |
| `include/afire/demo/AfirePixShowcase2DDemo.hpp` | Minimal 2D demo |
| `src/afire/demo/AfirePixShowcase2DDemo.cpp` | Loads atlas under `/sprites/afire_pix/` |

## Assets

After building art in afire-pix:

```bash
PYTHONPATH=scripts python3 pixel-art/ember_courier/build.py
PYTHONPATH=scripts python3 pixel-art/ref_youth/build.py
python -m afirepix validate pixel-art/ember_courier/out
python -m afirepix validate pixel-art/ref_youth/out

# Afire as sibling checkout "afire"
DEST=../afire/assets/sprites/afire_pix
mkdir -p "$DEST"
for pack in ember_courier ref_youth male_hero; do
  if [ -f "pixel-art/$pack/out/$pack.png" ]; then
    cp "pixel-art/$pack/out/$pack.png" "pixel-art/$pack/out/$pack.afire-atlas.json" "$DEST/"
  fi
done
```

Demo **30 — Afire-pix atlas** (Afire menu title may still say Afire-pix until updated in
the engine) can load packs from `/sprites/afire_pix/`.

Production packs: `pixel-art/<pack>/out/` → `../afire/assets/sprites/<pack>/`.
See [references/paths-and-privacy.md](../references/paths-and-privacy.md).

## Run the demo

Build Afire, launch **AfireDemo**, open the atlas showcase demo.

- **Space** — cycle animation clips from the manifest
- **Scroll** — zoom ortho camera

## Use the loader in your game

```cpp
#include "afire/demo/AfirePixAtlasLoad.hpp"

AfirePixAtlasManifest manifest{};
Utf8String manifestPath{};
if (TryLoadAfirePixAtlasManifest("/sprites/afire_pix/ember_courier.afire-atlas.json", manifest, manifestPath)) {
    Texture2D tex{Utf8String("MyAtlas")};
    if (TryLoadAfirePixAtlasTexture(manifest, manifestPath, tex)) {
        tex.SetSceneUploadNearest(true);
        auto texPtr = MakeShared<Texture2D>(MoveTemp(tex));
        world.RegisterTexture(texPtr, "game/my_atlas");
        // ... SpriteComponent + SpriteAnimatorComponent ...
        auto* anim = object->AddComponent<SpriteAnimatorComponent>();
        ApplyAfirePixManifestToAnimator(manifest, *anim);
    }
}
```

Move `AfirePixAtlasLoad.*` from `afire/demo/` to a production module when you ship a game.

## Pre-ship checklist

- [ ] `python -m afirepix validate` passed on the pack copied to Afire
- [ ] `SetSceneUploadNearest(true)` on pixel art textures
- [ ] Clip names in C++ match manifest (`idle`, `walk`, …)
