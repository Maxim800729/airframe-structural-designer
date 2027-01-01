# Validation of milestone 0.2

## Shared web / Java / NX planform and portfolio media

- Java 21 offline Maven verify passed: 34 JUnit cases, zero failures/errors/skips. Fourteen pure Python NX tests passed outside NX and again inside NX 12.
- The live Java API and independent NX section mathematics agreed for the legacy, swept and kinked fixtures: section count, span, chord, leading-edge offset and integrated wing area. The same guard now runs against the CI container.
- Browser checked the swept-wing preset, both interface languages, the 17.48 m² area display, 28.93 mm beam tip deflection, 25 rib stations and export of sweep/kink SI values. No console warnings/errors or desktop horizontal overflow were observed. A disabled preset button discovered during inspection was fixed and exercised successfully.
- The actual downloaded JSON (12 m / 2.4 m / 0.9 m / 25° / 1.5 m) and byte-identical downloaded journal built a fresh part in NX 12. It saved 30 solid bodies: 4 webs, 25 ribs and 1 hidden envelope. Measured full span: 12000.000000000007 mm. Root/kink/tip section chords: 2400 / 1638.958627 / 900 mm; outer quarter-chord sweep: 25°. This is a geometry roundtrip, not a coupled strength calculation.
- README captures are actual application/NX screenshots. The 45-second silent MP4 is an edited sequence of those captures, with captions. No Siemens binaries or generated proprietary parts are committed.
- Local Docker engine access remains unavailable to the agent; the rebuilt Java 21 JAR is ready for the user's `run-docker-ready.cmd` update. Browser JSON re-import was attempted, but the file-picker automation did not complete; it is not claimed as verified.

## Docker update using the packaged application

- Added `run-docker-ready.cmd` and a Compose override that reuse the existing Airframe Java image and packaged JAR, avoiding Maven Central after the reported Surefire provider download timeout.
- Combined Compose configuration validated successfully. The prepared JAR was inspected and contains the RU/EN translation module. Runtime settings inherit the existing loopback binding, non-root image user and read-only filesystem configuration.
- The helper checks that the base image exists, disables pulls/build networking, and polls the translation resource before reporting success. Engine execution from this agent remains blocked by Windows pipe access; the user's local helper performs the update.

## Russian / English interface

- Browser checked RU/EN switching, localized static labels, SVG annotations, units, decimal separators, assumptions and accessible labels. Input values and dirty/export-disabled state remained intact when switching languages. Russian preference survived page reload.
- Required/range validation messages follow the selected language. A real HTTP error for crossed spars translated immediately between Russian and English without changing the invalid input or enabling exports.
- Repackaged JAR started with Java 21 and served the new translation module and complete interface on port 8082. The reference result remained 13.95 mm (displayed as 13,95 in Russian), with 21 ribs. JSON download retained SI numbers and original exchange keys; no console errors/warnings or horizontal document overflow were observed at the desktop viewport.
- Both JavaScript files passed syntax checks. Local Docker rebuild is blocked by Windows engine pipe access denial in this environment; the updated source and packaged JAR are ready, and `run-docker.cmd` rebuilds the user's running container.

## Trailing-edge kink variant

- NX 12 built and saved the 12 m structure using separate inner/outer panel lofts joined at Y=±1500 mm. The reference sections have chords 2400 mm, 1638.958627 mm and 900 mm at root, kink and tip. Root and kink trailing-edge X both equal -2400 mm; the leading edge stays straight. Outer quarter-chord sweep is 25 degrees; the inner quarter-chord sweep differs.
- Fourteen Python tests passed inside NX, including straight leading edge, unswept inner trailing edge, sharp planform slope change, invalid kink rejection, continuous spar centerlines, mirrored panels and 5 mm web normal thickness on each panel. All component solid/extent and 5 mm rib thickness checks passed; 25 ribs, 4 spar web bodies and 1 hidden envelope were saved.
- Historical milestone: kink was initially configured only in the NX fixture; the browser/API now exposes it (see the current milestone above).

## Swept NX variant

- NX 12 built and saved the 12 m span, 2.4/0.9 m chord variant at 25 degrees aft quarter-chord sweep. Nominal quarter-chord X is -600 mm at root and -3397.845949 mm at either tip (aft displacement 2797.845949 mm).
- Eleven Python tests passed inside NX, including swept section placement, symmetry, normal web thickness, and rejection of invalid sweep inputs. All 25 rib thickness checks and component solid/extent checks passed; 4 webs, 25 ribs and 1 hidden envelope were saved.
- Historical milestone: swept CAD was initially configured only in the NX fixture; the browser/API now exposes `quarterChordSweepDeg`. `chordwiseExtentMm` reports the swept bounding-box extent; `maxChordMm` records the maximum nominal section chord.

## Forward-facing orientation

- Rebuilt the full structure in NX 12 with the noses facing +X and trailing edges toward -X, matching the user's chosen view. Quarter-chord X is -450 mm at root and tips; zero quarter-chord sweep is preserved.
- Ten Python tests passed inside NX, including forward nose orientation, front spar ahead of rear spar, section symmetry, wall thickness and quarter-chord alignment. Saved part contains 25 ribs, 4 web bodies and 1 hidden envelope.

## Zero quarter-chord sweep

- NX 12 rebuilt the 12 m structure after shifting both tip sections aft by 225 mm. Reference quarter-chord X is 450 mm at root and both tips; declared quarter-chord sweep is 0 degrees. The part saved with 4 web solids, 25 rib solids and a hidden reference envelope; solid extents and all 5 mm rib thicknesses passed the journal checks.
- Nine Python tests passed inside NX's Python runtime, including zero quarter-chord sweep for normal taper, reverse taper and equal chords, plus spar normal thickness and left/right symmetry. Frontend JavaScript syntax check passed.

## Spars and ribs extension

- IntelliJ Maven `verify` on Java 21 passed: 30 JUnit cases, zero failures/errors/skips (14 calculator, 2 CLI, 2 airfoil, 3 planform, 3 structure, 6 HTTP).
- NX 12 built and saved the 12 m full-span wing with 4 separate spar web bodies, 25 rib bodies and 1 hidden reference envelope. All components were solid, within span bounds; rib bounding-box thicknesses were 5 mm. Layers 10/11 were made selectable and component visibility was checked interactively.
- Browser checked 20%/65% spars, 0.5 m pitch, 5 mm walls, 25 rib stations, unchanged 28.93 mm beam tip deflection, structure disable/re-enable and rejected crossed spars with exports disabled. JSON download preserved SI values (.20, .65, .005 m); no console warnings/errors were observed.
- CI [50883326084](https://github.com/Maxim800729/airframe-structural-designer/actions/runs/50883326084) passed for `58a8979`: Java verification, eight pure Python exchange/profile/layout tests, Docker image build and live container smoke test (1m 24s). NX geometry itself was exercised locally in the installed NX 12.
- Geometry is a prototype: joints overlap; no flanges, cutouts, skin, mass/stiffness extraction or strength sizing. NX coverage beyond the reference dimensions and installed version is not established.

## Passed

- Full Maven `verify` in IntelliJ IDEA using JDK 21.0.8: BUILD SUCCESS, exit code 0.
- 23 JUnit cases: WingCalculatorTest 14, MainTest 2, WingGeometryTest 3, AnalysisApiTest 4; zero failures, errors or skipped cases.
- HTTP tests start the real Spring Boot server and check reference values, planform area, independent beam stiffness, invalid/missing/malformed requests, page and health endpoint.
- Packaged executable Spring Boot JAR started with Java 21 and served the browser interface on loopback port 8080.
- Browser checks: reference values (5.00 kN, 12.50 kN*m, 13.95 mm), reversed load (-13.95 mm), dirty parameters disable exports, station slider reaches x=5 m, reference reset, JSON and CSV downloads. Exported files contain 101 stations and the reference tip displacement.
- Browser console: no errors or warnings during those checks.
- Responsive inspection at 1440 px and 390 px: no document horizontal overflow.
- Frontend JavaScript syntax check passed.
- `docker compose config --quiet` passed.
- GitHub Actions run [50869635171](https://github.com/Maxim800729/airframe-structural-designer/actions/runs/50869635171) passed for commit `d136b76`: Maven verification, Docker image build, and a live container smoke test of `/api/health` and the home page. Total duration: 2 minutes. The first run exposed a pipe-output issue in the smoke check; the check now saves the full page before checking its contents.
- Published public source: [Maxim800729/airframe-structural-designer](https://github.com/Maxim800729/airframe-structural-designer).

## Not verified

- Local Windows Docker execution: the installed Docker CLI cannot access the Windows engine pipe from this environment (permission denied). Image build and runtime were verified on the GitHub-hosted Linux runner instead.
- Project JSON import has not been exercised through the browser file picker.
- NX coverage beyond the reference dimensions/profile and installed NX 12 release is not established.

The automated Windows shell previously failed Maven classpath resolution with Java `WindowsLinkSupport.getRealPath` / ZIP filesystem `AccessDeniedException`. The completed build and all 23 tests ran through IntelliJ's Maven integration. Runtime execution of the packaged JAR subsequently succeeded from the shell.

This test suite validates the documented simplified beam model, not structural airworthiness or CAD-derived stiffness.

## NX adapter milestone

- Java tests: 26 cases passed in IntelliJ Maven verification, including closed airfoil contour, reference ordinate, thickness scaling and REST geometry/beam independence.
- NX 12 interactive journal run created and saved `nx/generated/airframe_wing_ac7c0b3c9a54.prt` and a JSON dimension report. Two solid bodies; measured full-span bounding box 10000.000000000005 mm and maximum chord bounding box 1800.0306031576354 mm for the nominal 10000/1800 mm reference.
- Python bindings were exercised in the installed NX 12: explicit NX null objects, floating-point coordinates and UF ModlGeneral bounding-box API.
- Generated parts, machine-specific reports and error logs are excluded from Git. Pure Python exchange tests are included in CI; they do not execute NX.
- Adapter CI [50876810635](https://github.com/Maxim800729/airframe-structural-designer/actions/runs/50876810635) passed for commit `58a75b6`: 26 Java test cases, 5 pure Python exchange cases, Docker build and container smoke test. NX is exercised separately on Windows; the hosted runner does not run NX.
- Browser verification: changing thickness to 18% updates the profile view and JSON parameters/contour, while the reference beam tip displacement remains 13.95 mm; no console errors were observed.
