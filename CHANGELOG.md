# CHANGELOG

<!-- version list -->

## v1.2.0 (2026-12-29)

### Bug Fixes

- Preserve browser 3D shade boundaries
  ([`5e2a3bb`](https://github.com/shnikita-cr/super-snake/commit/5e2a3bb8144c1df0a5e6d6422b412c8e35e2ff98))

- Render browser 3D colors
  ([`68ea572`](https://github.com/shnikita-cr/super-snake/commit/68ea572f11a1b5b22e63e78dbec876a1f86a665a))

### Chores

- Add black lib
  ([`3f66cc7`](https://github.com/shnikita-cr/super-snake/commit/3f66cc77c1c5c80bac5569178765ad4a6721b65f))

### Features

- Add Playwright E2E tests for web edition
  ([`735fdfa`](https://github.com/shnikita-cr/super-snake/commit/735fdfa65417b36966ac7ea8cf54031ec66277d1))


## v1.1.3 (2026-12-28)

### Bug Fixes

- Preserve browser 3D shade boundaries ([#27](https://github.com/shnikita-cr/super-snake/pull/27),
  [`5724c55`](https://github.com/shnikita-cr/super-snake/commit/5724c55c20dabb46e4f748863462ca7427173548))

- Render browser 3D colors ([#27](https://github.com/shnikita-cr/super-snake/pull/27),
  [`5724c55`](https://github.com/shnikita-cr/super-snake/commit/5724c55c20dabb46e4f748863462ca7427173548))


## v1.1.2 (2026-12-28)

### Bug Fixes

- Return to menu on q ([#26](https://github.com/shnikita-cr/super-snake/pull/26),
  [`92c491c`](https://github.com/shnikita-cr/super-snake/commit/92c491cbf73390c0afd13cff4424d4b0d6c376f4))

- Use current setup-python runtime ([#23](https://github.com/shnikita-cr/super-snake/pull/23),
  [`9577e33`](https://github.com/shnikita-cr/super-snake/commit/9577e33a0e244f2e8512ae121488b15c5b2f87fa))


## v1.1.1 (2026-12-28)

### Bug Fixes

- Update setup-uv cache action ([#25](https://github.com/shnikita-cr/super-snake/pull/25),
  [`f7011c7`](https://github.com/shnikita-cr/super-snake/commit/f7011c7af6b3c0d268fa6a11246168d3fb47775b))

### Documentation

- Require GitHub Actions warning checks ([#24](https://github.com/shnikita-cr/super-snake/pull/24),
  [`4b4a576`](https://github.com/shnikita-cr/super-snake/commit/4b4a57623f27c1839cacc2d9d0a0228e0ed89dc2))


## v1.1.0 (2026-12-28)

### Features

- Add browser-safe q exit ([#22](https://github.com/shnikita-cr/super-snake/pull/22),
  [`70d0fea`](https://github.com/shnikita-cr/super-snake/commit/70d0fea7cdba39d1915ac29190486c15e13c26dd))


## v1.0.4 (2026-12-27)

### Bug Fixes

- Align web and release builds
  ([`bd572cc`](https://github.com/shnikita-cr/super-snake/commit/bd572cc7ac555cca34dcf233446350c36d756b88))

- Keep web return in the browser loop and add sound
  ([`bd572cc`](https://github.com/shnikita-cr/super-snake/commit/bd572cc7ac555cca34dcf233446350c36d756b88))

- Preserve saved theme names
  ([`bd572cc`](https://github.com/shnikita-cr/super-snake/commit/bd572cc7ac555cca34dcf233446350c36d756b88))

- Shrink desktop release binaries
  ([`bd572cc`](https://github.com/shnikita-cr/super-snake/commit/bd572cc7ac555cca34dcf233446350c36d756b88))


## v1.0.3 (2026-12-27)

### Bug Fixes

- Check if release exists before creating
  ([`f838035`](https://github.com/shnikita-cr/super-snake/commit/f8380356a71cbfc101e66c6cf5422d2f227e17b6))


## v1.0.2 (2026-12-27)

### Bug Fixes

- Expose release job outputs for dependent jobs
  ([`c581a94`](https://github.com/shnikita-cr/super-snake/commit/c581a94ffb48b3a72ecec873c4c0525125e032e4))


## v1.0.1 (2026-12-27)

### Bug Fixes

- Restore steps keyword in build jobs
  ([`a1f5a40`](https://github.com/shnikita-cr/super-snake/commit/a1f5a40b8db5a0aba49c2d6b8a94cd1f1649929e))


## v1.0.0 (2026-12-27)

### Bug Fixes

- Add Linux condition to Qt dependencies step
  ([#17](https://github.com/shnikita-cr/super-snake/pull/17),
  [`af567f2`](https://github.com/shnikita-cr/super-snake/commit/af567f2a62cdd60bd0fb548d98d829483bda286c))

- Add missing build-linux job to release workflow
  ([#18](https://github.com/shnikita-cr/super-snake/pull/18),
  [`0caef1f`](https://github.com/shnikita-cr/super-snake/commit/0caef1ff0c97a4720aef6f561822c503693a9ac2))

- Simplify semantic-release build command
  ([#19](https://github.com/shnikita-cr/super-snake/pull/19),
  [`831c012`](https://github.com/shnikita-cr/super-snake/commit/831c012be05f6d0a51fafc03847f4f801a540152))

- Skip build in semantic-release configuration
  ([#20](https://github.com/shnikita-cr/super-snake/pull/20),
  [`58bfabb`](https://github.com/shnikita-cr/super-snake/commit/58bfabb9b228564427c83a4d25051c6b8ef6230a))

### Features

- Add python-semantic-release for automated versioning
  ([#16](https://github.com/shnikita-cr/super-snake/pull/16),
  [`4cf4454`](https://github.com/shnikita-cr/super-snake/commit/4cf4454e4b21a80b8ee1725732e36340e807af44))


## v0.1.10 (2026-12-28)

### Bug Fixes

- Enforce two-player collision rules in engine
  ([#15](https://github.com/shnikita-cr/super-snake/pull/15),
  [`6a40797`](https://github.com/shnikita-cr/super-snake/commit/6a40797da75348a88c27cf9da8ee694829214fa2))


## v0.1.9 (2026-12-28)

### Bug Fixes

- Display the web canvas at its native size
  ([#9](https://github.com/shnikita-cr/super-snake/pull/9),
  [`7397adb`](https://github.com/shnikita-cr/super-snake/commit/7397adbf309e5961de206ef70bab96a9698f49c2))

- Implement 3D view and two-player controls in web edition
  ([#10](https://github.com/shnikita-cr/super-snake/pull/10),
  [`cad30fa`](https://github.com/shnikita-cr/super-snake/commit/cad30fa63f20d1e612770a8b611f3544f27d47e6))

- Use package entry point for PyInstaller builds
  ([#11](https://github.com/shnikita-cr/super-snake/pull/11),
  [`fad4ee9`](https://github.com/shnikita-cr/super-snake/commit/fad4ee98d010137d9062c6fe14a8cac00090ab16))

### Chores

- Add build artifacts to gitignore ([#10](https://github.com/shnikita-cr/super-snake/pull/10),
  [`cad30fa`](https://github.com/shnikita-cr/super-snake/commit/cad30fa63f20d1e612770a8b611f3544f27d47e6))


## v0.1.8 (2026-12-27)

### Bug Fixes

- Improve web loading message colors
  ([`067cbdb`](https://github.com/shnikita-cr/super-snake/commit/067cbdbadfe7e7d13388519a8d668fe3f1b998fa))


## v0.1.7 (2026-12-27)

### Bug Fixes

- Match web game speed to engine interval ([#7](https://github.com/shnikita-cr/super-snake/pull/7),
  [`2888350`](https://github.com/shnikita-cr/super-snake/commit/2888350cd67f8b57f51fbcaf7d74bea79c31fea8))


## v0.1.6 (2026-12-27)

### Bug Fixes

- Add Players option handling to web Menu ([#6](https://github.com/shnikita-cr/super-snake/pull/6),
  [`2274b67`](https://github.com/shnikita-cr/super-snake/commit/2274b67b8675ee1b8d38d5ef3cef9964639f86e2))

- Skip web menu tests when pygame not installed
  ([`16deed8`](https://github.com/shnikita-cr/super-snake/commit/16deed85d35fe39c6ef4e2c1b82840854f5d5047))


## v0.1.5 (2026-12-27)

### Bug Fixes

- Rewrite relative imports in shared engine modules for web build
  ([#5](https://github.com/shnikita-cr/super-snake/pull/5),
  [`6277018`](https://github.com/shnikita-cr/super-snake/commit/62770180266ca0460e5a8cb1948c99aa6f56fb87))


## v0.1.4 (2026-12-26)

### Chores

- Ignore generated pages artifact
  ([`07ee4da`](https://github.com/shnikita-cr/super-snake/commit/07ee4da2c2803ed0b14c4f725dc7a0da0ad35cc2))


## v0.1.3 (2026-12-26)

### Bug Fixes

- Fill pygbag cookiecutter placeholders in the pages template
  ([#4](https://github.com/shnikita-cr/super-snake/pull/4),
  [`3cfbec5`](https://github.com/shnikita-cr/super-snake/commit/3cfbec5727920eeb3cd2afcbad85b37eb71320b1))


## v0.1.2 (2026-12-26)

### Bug Fixes

- Build web bundle through web_build.py with flat imports
  ([#3](https://github.com/shnikita-cr/super-snake/pull/3),
  [`67a3e93`](https://github.com/shnikita-cr/super-snake/commit/67a3e93a07c3e1dfe6497c17e3664b8b35df9867))

- Remove BrowserFS script and hide xterm measuring div
  ([#2](https://github.com/shnikita-cr/super-snake/pull/2),
  [`99422e3`](https://github.com/shnikita-cr/super-snake/commit/99422e32de44fd2e2128731dac9dcd81f480b46d))

### Features

- 3D view and web bundle build ([#3](https://github.com/shnikita-cr/super-snake/pull/3),
  [`67a3e93`](https://github.com/shnikita-cr/super-snake/commit/67a3e93a07c3e1dfe6497c17e3664b8b35df9867))

- Add View menu toggle to the web edition ([#3](https://github.com/shnikita-cr/super-snake/pull/3),
  [`67a3e93`](https://github.com/shnikita-cr/super-snake/commit/67a3e93a07c3e1dfe6497c17e3664b8b35df9867))

- Add View option with 2D/3D toggle ([#3](https://github.com/shnikita-cr/super-snake/pull/3),
  [`67a3e93`](https://github.com/shnikita-cr/super-snake/commit/67a3e93a07c3e1dfe6497c17e3664b8b35df9867))

- Render 3D view on the PyQt6 board ([#3](https://github.com/shnikita-cr/super-snake/pull/3),
  [`67a3e93`](https://github.com/shnikita-cr/super-snake/commit/67a3e93a07c3e1dfe6497c17e3664b8b35df9867))


## v0.1.1 (2026-12-26)

### Bug Fixes

- Add font and multimedia libraries to the check image
  ([`4356c7f`](https://github.com/shnikita-cr/super-snake/commit/4356c7f9aab61b4ff55f081af80281bfc90e9f09))

- Archive Windows binary with Compress-Archive
  ([`5102aaa`](https://github.com/shnikita-cr/super-snake/commit/5102aaa1290c89f0ae76ee60d1e2be95fc1a281e))

- Checkout repository in release job
  ([`689f145`](https://github.com/shnikita-cr/super-snake/commit/689f145c1305831b69768888cbe4b5a0433fb195))

- Correct PyInstaller command syntax for Windows
  ([`76d699c`](https://github.com/shnikita-cr/super-snake/commit/76d699c2745406dd7569c8e003f9d1aed89ae99e))

- Fetch tags in release workflow and fix Windows build command
  ([`f819871`](https://github.com/shnikita-cr/super-snake/commit/f8198713fdfa40952b9ebad31b2623da37e18657))

- Install multimedia runtime libraries for Qt tests on ubuntu
  ([`f2dc885`](https://github.com/shnikita-cr/super-snake/commit/f2dc8854918e7a7b5489dac519091ee509713f62))

- Update action versions to remove Node.js 20 deprecation warnings
  ([`e2cdf45`](https://github.com/shnikita-cr/super-snake/commit/e2cdf458877cc2ef4ddac8e59970d4ddcc941826))

- Use platform-specific PyInstaller data separator
  ([`64fb783`](https://github.com/shnikita-cr/super-snake/commit/64fb783455e61c4bea5bb6201d46eaa525574c41))

### Build System

- Add project metadata, lockfile, and VCS-based version
  ([`7d1d02d`](https://github.com/shnikita-cr/super-snake/commit/7d1d02d23c14d9f6c5ba6a886c62a7dbbbbde649))

### Continuous Integration

- Add GitHub Actions workflow and Docker check image
  ([`90c0106`](https://github.com/shnikita-cr/super-snake/commit/90c01063ace3e92ababe25f8000380b6bbd7cdd0))

- Build web game into pages and automate releases
  ([`8ddf9a4`](https://github.com/shnikita-cr/super-snake/commit/8ddf9a43508450ab1e502f9d4d087046905c0fc7))

### Documentation

- Add agent working agreement
  ([`eea22bf`](https://github.com/shnikita-cr/super-snake/commit/eea22bf21f65347bddbb41808119474ff503ef63))

### Features

- Add difficulty levels that set the step interval
  ([`677e65a`](https://github.com/shnikita-cr/super-snake/commit/677e65aefa0ae8e0b0e2a48d4abdd8bc601b6175))

- Add milestone messages and expanded game over screen
  ([`97d8d67`](https://github.com/shnikita-cr/super-snake/commit/97d8d6737055ab031cf98d3e9deb546255f4ef4e))

- Add obstacle mode with static blocks
  ([`f620e02`](https://github.com/shnikita-cr/super-snake/commit/f620e025b97b15600d5b8c2d6cef388c7c47a9ec))

- Add pygbag web build with pygame port
  ([`9cc2192`](https://github.com/shnikita-cr/super-snake/commit/9cc21928705794e2e68047e8249995992ab58887))

- Add score-based speed-up and persistent highscore
  ([`87faaad`](https://github.com/shnikita-cr/super-snake/commit/87faaad7ef1db259c058537929d3ac14be9d142c))

- Add selectable color themes
  ([`fb50f18`](https://github.com/shnikita-cr/super-snake/commit/fb50f184844857e8a13814f41012444641e5c20a))

- Add selectable field sizes
  ([`d39742a`](https://github.com/shnikita-cr/super-snake/commit/d39742a1bbf2bd5cd17c233ddcbe17528ec08d79))

- Add sound effects with mute toggle
  ([`3e5f06a`](https://github.com/shnikita-cr/super-snake/commit/3e5f06a2b40c101d832e2d0d9b19e632cb0f95ff))

- Add start menu with option navigation
  ([`832c2c0`](https://github.com/shnikita-cr/super-snake/commit/832c2c05210ca842151b393f3125d5fd9e925756))

- Add timed bonus food worth extra points
  ([`714cfb6`](https://github.com/shnikita-cr/super-snake/commit/714cfb6c06dfecc832c610da9009c710257f90e9))

- Add timed bonus food worth extra points
  ([`06df17b`](https://github.com/shnikita-cr/super-snake/commit/06df17b1ba72d186847eaa4ed87301b9651392a3))

- Add two-player mode with independent snakes
  ([`7c1f9e5`](https://github.com/shnikita-cr/super-snake/commit/7c1f9e54b758a62586497f5e129fe96c5572f61c))

- Automatic versioning and release artifacts
  ([`99918b9`](https://github.com/shnikita-cr/super-snake/commit/99918b9cfd7831a245266903d48b53cb41d91ea7))

- Pause automatically when the window loses focus
  ([`48f60fd`](https://github.com/shnikita-cr/super-snake/commit/48f60fdd26a38b85454435149c6612f27b41b39a))

- Persist game settings in settings.json
  ([`57b4afa`](https://github.com/shnikita-cr/super-snake/commit/57b4afad7d0633f04bf03fc00dad8aeb0429e4bb))

- Show speed level and NEW BEST in the HUD
  ([`d33c42d`](https://github.com/shnikita-cr/super-snake/commit/d33c42daec4e26ace0043f16add586e588471e50))

- Show the project version in the window title
  ([`cb12b6c`](https://github.com/shnikita-cr/super-snake/commit/cb12b6cdb0064f5330ab205d4b05b0da506f1653))

### Refactoring

- Extract game engine into shared modules for desktop and web
  ([`83aff3a`](https://github.com/shnikita-cr/super-snake/commit/83aff3a485405b98092941d09f63ad7ec5c49436))

- Move sources into src/snake package
  ([`346008f`](https://github.com/shnikita-cr/super-snake/commit/346008ff62b606c0406d6c229eeabc0412fe86f7))

- Remove the terminal edition
  ([`4a9fac5`](https://github.com/shnikita-cr/super-snake/commit/4a9fac5dc2b8076fd20d0fbef628d4c1240f36e7))

- Translate game sources to English
  ([`7e67f38`](https://github.com/shnikita-cr/super-snake/commit/7e67f383e4c3b4e71c424c578d897581c0d2f6c3))

- Wire web edition to shared engine
  ([`c9e8d41`](https://github.com/shnikita-cr/super-snake/commit/c9e8d41f298a4f43fc865710d3408cd5904ca554))

### Testing

- Add pytest suite for game logic and GUI
  ([`07526c4`](https://github.com/shnikita-cr/super-snake/commit/07526c4a1477bf3f72a566178acd83751313b39a))


## v0.1.0 (2026-12-26)

- Initial Release
