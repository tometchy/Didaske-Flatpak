# Didaske Flatpak distribution

This repository hosts the signed Didaske ALPHA OSTree repository at
`https://tometchy.github.io/Didaske-Flatpak/repo/`. It has its own GitHub Pages
publication budget; no DNS changes and no signing secrets are needed here.

The main [Didaske repository](https://github.com/tometchy/Didaske) builds and
signs the packages for aarch64 and x86_64, tests them, publishes a versioned
repository archive as a prerelease asset, and dispatches this workflow with
its digest and source revision. Only a dispatch from main can publish.
The workflow checks the archive digest, safe extraction, the established
public signing key, signed version, both OSTree refs and the independent
950 MB budget before deploying a Pages artifact. It refuses to roll back
to an older published version.

Do not upload packages or keys to Git history. Do not configure a custom
domain. Existing installations must keep their current identity and trust
key; migration from the old URL is managed in Didaske, not here.
