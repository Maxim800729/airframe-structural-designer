# Airframe Structural Designer

Java 21 wing analysis application connecting a bilingual browser interface, a REST API and Siemens NX Open. Configure a swept wing with a trailing-edge kink, inspect beam response, and export the same parameters to build spar webs and ribs in NX.

![English workbench with the 12 m swept-wing example](docs/media/workbench-overview.jpg)

**[Watch the 45-second silent walkthrough](docs/media/airframe-demo.mp4)** · [Русский интерфейс](docs/media/workbench-ru.jpg) · [NX structure](docs/media/nx-structure.png)

The demonstration is an edited sequence of actual application and NX captures. It illustrates the workflow; it does not imply a coupled finite-element or aerodynamic analysis.

## Run locally

Requires JDK 21 and Maven 3.9 or later.

```shell
mvn verify
java -jar target/airframe-structural-designer-0.2.0-SNAPSHOT.jar
```

Open http://localhost:8080. On Windows, `run-web.cmd` starts the packaged application. The server binds to loopback by default. The interface needs no Node.js, CDN or separate frontend build.

For the console demonstration:

```shell
java -jar target/airframe-structural-designer-0.2.0-SNAPSHOT.jar --cli
java -jar target/airframe-structural-designer-0.2.0-SNAPSHOT.jar --cli 5 1000 70e9 8e-5
```

Arguments are semi-span L (m), signed uniform load q (N/m), Young's modulus E (Pa), and second moment of area I (m^4). In the browser E is entered in GPa; the API uses SI throughout.

## Docker

```shell
docker compose up --build -d
# Open http://localhost:8080
docker compose down
```

The multi-stage image runs Java 21 as a non-root user. Compose exposes the application on local port 8080, with a read-only container filesystem and temporary `/tmp`. NX runs separately on Windows.

If Maven Central is unavailable during a local rebuild, Windows users with an existing `airframe-structural-designer:0.2.0` image can run `run-docker-ready.cmd`. It copies the already packaged `target/airframe-structural-designer-0.2.0-SNAPSHOT.jar` into a small local build context and reuses that image's Java runtime. It performs no Maven build or dependency download, preserves the Compose runtime restrictions and port, and verifies that `/i18n.js` is served before reporting success. This uses the packaged JAR as-is; rebuild the JAR when source changes. The standard Dockerfile and CI still build and verify from source.

## Interface and API

- Planform with equal geometric scale on both axes; shear, moment and deflection plots.
- Quarter-chord sweep and optional trailing-edge kink shared by the browser, API, project JSON and NX journal. The drawing includes piecewise spar lines, ribs and kink markers.
- **Load swept-wing example** sets a 12 m span, 2.4/0.9 m chords, 25° outer-panel sweep and a break 1.5 m from the root. Full wing area is 17.483752 m²; the beam example retains 28.928571 mm tip deflection.
- Station slider, input validation, saved local parameters and reference case reset.
- RU / EN interface switch, saved language preference, localized numbers, chart labels and validation messages. Switching language preserves inputs and calculation state; JSON/CSV exchange keeps SI field names and numeric values.
- Project JSON import/export (schema 1, SI); CSV results export.
- `GET /api/health`: availability and version.
- `POST /api/analyze`: JSON fields `semiSpanM`, `rootChordM`, `tipChordM`, `uniformLoadNPerM`, `youngModulusPa`, `secondMomentM4`; optional `intervals` (1..1000, default 100) and `thicknessRatio` (0.06..0.24, default 0.12). Returns geometry, summary, sampled sections and assumptions. Invalid input returns HTTP 400.
- Optional `quarterChordSweepDeg` (-45..45, default 0) and `trailingEdgeKinkSpanM` (0 disables; otherwise at least 0.05 m from root and tip). `geometry.planformSections` contains the root, optional kink and tip as `{spanM, chordM, leadingEdgeAftM}`. Wing area integrates these linear panels, rather than assuming a single trapezoid.

## Engineering model

The root is fixed at x=0; the tip is free at x=L. Constant E and I, static uniform load, linear elasticity, small-deflection Euler-Bernoulli bending. Positive deflection follows positive q. V and M are signed outboard-load resultants; support reactions oppose applied load resultants.

```text
V(x) = q (L-x)
M(x) = q (L-x)^2 / 2
y(x) = q x^2 (6 L^2 - 4 L x + x^2) / (24 E I)
y(L) = q L^4 / (8 E I)
full span = 2 L
full wing area = sum over semi-span panels: delta-span * (inner chord + outer chord)
```

Reference: L=5 m, q=1000 N/m, E=70 GPa, I=8e-5 m^4 gives 5000 N root shear, 12500 N*m root moment and 13.950893 mm tip deflection. Chords 1.8/0.9 m give 13.5 m^2 wing area.

**Planform geometry and beam stiffness are independent inputs.** Changing chords or the CAD structure does not derive I, load or stiffness. The drawing shows the configured spars and rib stations. No skin, torsion, buckling, fatigue, aeroelasticity or certification assessment is implemented. This is an educational engineering prototype.

## Connecting Siemens NX

The NX Open journal in `nx/airframe_nx.py` reads exported project JSON and creates a new millimetre `.prt`. Enable **Spars & ribs** to build two spar webs per half-wing and separate full-profile ribs; disable it for two solid half-wing envelopes. The browser offers a NACA 00xx symmetric profile thickness (6–24%, default 12%), a normalized profile view and the journal download under **Know the model**.

Save the journal and `airframe-project.json` in the same folder, then play the journal inside NX (Alt+F8). Each run writes a unique `.prt` and dimension report under `generated/`. The supplied example can be used without the web application. See [Russian NX instructions](nx/README_RU.md).

The adapter uses closed-edge, cosine-sampled airfoil sections and NX cubic splines. Positive X points forward (flight direction), Y follows the span, Z points up; the chord runs toward negative X. Input lengths are metres and are explicitly converted to millimetres. Chords must be at least 0.01 m for this adapter. Files larger than 128 KB and unsupported schema/units are rejected. A legacy schema 1 file without `thicknessRatio` uses 0.12; absent `structureEnabled` preserves envelope-only geometry. Saved calculation results are ignored by the journal; it rebuilds from parameters.

Planform alignment defaults to **zero quarter-chord sweep**. Set sweep in the browser or project parameter `quarterChordSweepDeg` (-45..45 degrees; positive means aft sweep). With no kink, the aft leading-edge offset is `(rootChord - localChord) / 4 + abs(spanStation) * tan(sweep)`. Spar locations remain fractions of the local chord; web thickness is measured normal to each web. For span 12 m, chords 2.4/0.9 m and sweep 25 degrees, the tip quarter-chord is 2.797846 m aft of the root quarter-chord. See `nx/airframe-swept-project.json`.

For a cranked trailing edge, enter its distance from the root or load the swept-wing example (`nx/airframe-kink-project.json` contains the same parameters). Optional `trailingEdgeKinkSpanM` locates the break on each semi-span (zero disables it). This variant keeps the leading edge straight and the inner trailing edge unswept; `quarterChordSweepDeg` specifies the **outer panel** quarter-chord sweep. The 1.5 m break, 12 m span, 2.4/0.9 m chords and 25 degree outer sweep give a kink chord of 1.638959 m. Separate inner/outer panel lofts are united to retain the sharp break. Spar webs follow the same panels and remain separate from the ribs; no control surfaces or skin are added.

Optional API/project parameters: `structureEnabled` (default false for legacy requests), `frontSparRatio` (0.20), `rearSparRatio` (0.65), `ribSpacingM` (0.5), `sparThicknessM` (0.005), `ribThicknessM` (0.005). A fresh browser reference case enables structure. Rib spacing is a maximum: each semi-span is divided into equal bays, with one shared root rib and ribs at both tips (at most 201 ribs). Terminal ribs shift inboard by half their thickness. Spar thickness is measured normal to the web in plan view. Components are trimmed to the wing envelope, which is retained hidden on layer 20; red webs use layer 10 and green ribs layer 11. Joints overlap; no flanges, cutouts, skin, mass or stiffness extraction are included.

NX 12 verification of the 12 m wing with the default layout produced 4 spar web solids, 25 rib solids and 1 hidden reference envelope. All ribs measured 5 mm thick. These are geometry checks, not strength sizing.

A reference part was generated and saved in NX 12: 2 solids, 10000 mm full span, approximate bounding-box chord 1800.031 mm (nominal 1800 mm). This verifies a basic reference geometry, not all NX releases or the entire input range. The profile uses a closed trailing-edge modification of the NACA thickness law (coefficient -0.1036). Splines approximate the sampled profile.

NX runs locally as a separate process from Java 21 and Docker. No Siemens libraries or proprietary files are redistributed in the source repository. Thickness and chords do not derive I; structural response still uses the explicitly entered constant beam stiffness.

## Checks and structure

`mvn verify` runs engineering, geometry, CLI and HTTP integration tests (34 cases). Fourteen pure Python tests check NX exchange mathematics. GitHub Actions builds and starts the Docker image, then compares live Java section coordinates and area with the NX journal for legacy, swept and kinked fixtures using `scripts/check-cad-contract.py`. This check requires no Siemens installation and does not replace solid-body checks inside NX. See `VALIDATION.md` for checks actually run.

- `model` / `calculator`: framework-independent engineering core.
- `web`: validated REST boundary.
- `src/main/resources/static`: frontend, no package manager required.
- `src/test`: engineering and integration checks.
- `Dockerfile`, `compose.yaml`, `.github/workflows/ci.yml`: packaging and CI.

For Russian setup instructions see [START_HERE_RU.md](START_HERE_RU.md).
