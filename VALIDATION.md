# Validation of milestone 0.2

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
- NX Open adapter: not implemented, no NX-generated part or geometry verification.

The automated Windows shell previously failed Maven classpath resolution with Java `WindowsLinkSupport.getRealPath` / ZIP filesystem `AccessDeniedException`. The completed build and all 23 tests ran through IntelliJ's Maven integration. Runtime execution of the packaged JAR subsequently succeeded from the shell.

This test suite validates the documented simplified beam model, not structural airworthiness or CAD-derived stiffness.
