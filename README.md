# StaticServe (`OnTheVerg3/static-serve`)

Public static asset repository organized for serving versioned game assets, resource packs, and machine-readable integrity manifests (SHA-1 and SHA-256) over GitHub Pages HTTPS.

## Directory Layout

```text
.
├── .nojekyll                      # Disable Jekyll processing for static file hosts
├── catalog.json                   # Auto-generated index of all served assets + SHA-1/SHA-256 digests
├── scripts/
│   └── rebuild_catalog.py         # Deterministic manifest & checksum generator
└── minecraft/
    └── newron4/
        ├── manifest.json          # NewRON4 1.21.11 Java/Bedrock packs and optional Fabric client mod metadata
        ├── mods/
        │   └── newron4-bedrock-skins-1.0.0-mc1.21.11.jar
        └── packs/
            ├── newron4-java-1.21.11.zip
            └── newron4-bedrock.mcpack
```

## Updating Assets

1. Place or replace binary assets under the appropriate project namespace (for example `minecraft/<server>/packs/`).
2. Rebuild integrity manifests deterministically:
   ```powershell
   & "C:\Users\Admin\.pyenv\pyenv-win\versions\3.14.0\python.exe" scripts\rebuild_catalog.py
   ```
3. Commit and push to `main`.

## Security Policy

- Never store credentials, tokens, `.env` files, private keys, or internal network secrets in this repository.
- Only publish static, distributable client assets and public checksums.
