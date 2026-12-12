# Students of Local

Use [the blue cloud](logo.svg) on white or black. The [one-color mark](mark-mono.svg) takes the surrounding text color when inlined. Use black on light surfaces and white on dark surfaces. Keep all three leaves and the transparent opening.

The outline matches [Local Studio's favicon](https://github.com/Students-of-Local/local-studio-site/blob/12f7f3f27242cce0ca5119f04dfbc9db2e43ec5b/public/images/favicon.svg). Its fill is the Local Studio accent, `#346BF1`. The builder checks the complete SVG digest so an extra shape cannot change the artwork.

## Rebuild

Readers and apps use the published SVG or PNG directly. For artwork changes, use Node 22 or newer with `@resvg/resvg-wasm` 2.6.2 available to Node. The social cards use macOS Arial and Arial Bold. On other systems set `BRAND_FONT_DIR` to a directory containing the same `Arial.ttf` and `Arial Bold.ttf` files. Different font versions may change the card pixels.

Run from the repository root.

```sh
node brand/build.mjs
node brand/build.mjs --check
```

The first command renders the SVG variants, both PNG sizes and the two social cards. The second compares them byte for byte without writing. It also checks the shape at 16, 32 and 120 pixels. Changing the profile image file here does not update GitHub's separate organization avatar.
