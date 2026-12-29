# PUCHA|DEV

Official website: https://pucha.dev/

The site is deployed to GitHub Pages from the `main` branch. Before every deployment, `scripts/prepare_site.py` normalizes shared navigation, canonical URLs, structured metadata and social previews.

## Official brand source

The canonical artwork lives in `puchadave/assets/assets/img/puchadev/`. The GitHub Pages workflow downloads the selected original files from that repository during the build and creates optimized local WebP derivatives. The source repository is not modified.

### Selected website artwork

- `logo_schrift.png`: official header wordmark; displayed proportionally at desktop and mobile sizes.
- `banner_link_puchadev_v3.jpeg`: homepage hero banner and social preview.
- `IT-Infra-1.jpeg`: contextual visual on the IT architecture page.
- `Cybersec-2.jpeg`: contextual visual on the information-security page.
- `me.jpeg`: profile portrait on the profile page.
- `Von SUSE zu PUCHA_DEV.png`: brand-origin visual in the profile story.

Platform-specific artwork such as Facebook and Apple Business banners remains in the source asset repository and is not placed inside the website layout. Older banner revisions and ambiguous generated images are not used as competing visual elements.

## Image performance

The build creates responsive WebP variants at suitable widths, preserves aspect ratios, keeps the official logo's intrinsic proportions, and creates a 1200-pixel JPEG social preview. Content images use lazy loading; the homepage hero image is loaded with high priority. Original source images remain untouched in the central asset repository.

## Deployment

- GitHub Pages workflow: `.github/workflows/pages.yml`
- Default branch: `main`
- Custom domain: `pucha.dev`

## Header logo

The shared navigation renders the official `logo_schrift.png` asset as an image only. Transparent outer padding is trimmed during the build, while the logo artwork and its proportions are preserved. The image scales naturally instead of being forced into a square or a fixed-width placeholder.
