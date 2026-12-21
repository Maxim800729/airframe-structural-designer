# Airframe Structural Designer

Java 21 wing analysis application with a browser interface, REST API and Docker packaging. Enter beam and trapezoidal planform parameters, inspect distributions along the semi-span, and export a project JSON or results CSV.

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

## Interface and API

- Planform with equal geometric scale on both axes; shear, moment and deflection plots.
- Station slider, input validation, saved local parameters and reference case reset.
- Project JSON import/export (schema 1, SI); CSV results export.
- `GET /api/health`: availability and version.
- `POST /api/analyze`: JSON fields `semiSpanM`, `rootChordM`, `tipChordM`, `uniformLoadNPerM`, `youngModulusPa`, `secondMomentM4`; optional `intervals` (1..1000, default 100). Returns geometry, summary, sampled sections and assumptions. Invalid input returns HTTP 400.

## Engineering model

The root is fixed at x=0; the tip is free at x=L. Constant E and I, static uniform load, linear elasticity, small-deflection Euler-Bernoulli bending. Positive deflection follows positive q. V and M are signed outboard-load resultants; support reactions oppose applied load resultants.

```text
V(x) = q (L-x)
M(x) = q (L-x)^2 / 2
y(x) = q x^2 (6 L^2 - 4 L x + x^2) / (24 E I)
y(L) = q L^4 / (8 E I)
full span = 2 L
full wing area = L (root chord + tip chord)
```

Reference: L=5 m, q=1000 N/m, E=70 GPa, I=8e-5 m^4 gives 5000 N root shear, 12500 N*m root moment and 13.950893 mm tip deflection. Chords 1.8/0.9 m give 13.5 m^2 wing area.

**Planform geometry and beam stiffness are independent inputs.** Changing chords does not derive I, load or stiffness. Rib lines in the drawing are illustrative. No airfoil, spar/skin structure, torsion, buckling, fatigue, aeroelasticity or certification assessment is implemented. This is an educational engineering prototype.

## Connecting Siemens NX

Planned data path: browser → Java API → project JSON → NX Open journal running inside NX → `.prt` model.

The JSON already contains SI dimensions for the wing planform. A future adapter must validate its schema, convert metres to the NX part's length units, and create geometry using APIs supported by the installed NX release. A first milestone can create an unswept trapezoidal outline. A solid wing additionally needs an airfoil or an explicit thickness model; those parameters are not yet present.

NX Open integration is **not implemented or tested**. NX 12 and this Java 21 service should run in separate processes; compatibility with NX's Java runtime must not be assumed. No NX libraries or proprietary files are distributed in this project. Docker packages the web calculation service, not NX.

## Checks and structure

`mvn verify` runs engineering, geometry, CLI and HTTP integration tests. GitHub Actions additionally defines an image build and container smoke test; see `VALIDATION.md` for checks actually run.

- `model` / `calculator`: framework-independent engineering core.
- `web`: validated REST boundary.
- `src/main/resources/static`: frontend, no package manager required.
- `src/test`: engineering and integration checks.
- `Dockerfile`, `compose.yaml`, `.github/workflows/ci.yml`: packaging and CI.

For Russian setup instructions see [START_HERE_RU.md](START_HERE_RU.md).
