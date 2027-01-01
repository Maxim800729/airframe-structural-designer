package com.airframe.web;

import com.airframe.calculator.WingCalculator;
import com.airframe.model.CantileverWing;
import com.airframe.model.SectionResult;
import com.airframe.model.WingGeometry;
import com.airframe.model.AirfoilProfile;
import com.airframe.model.WingStructure;
import jakarta.validation.Valid;
import java.util.List;
import java.util.Map;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class AnalysisController {
    private final WingCalculator calculator = new WingCalculator();

    @GetMapping("/api/health")
    public Map<String, String> health() {
        return Map.of("status", "UP", "version", "0.2.0");
    }

    @PostMapping("/api/analyze")
    public AnalysisResponse analyze(@Valid @RequestBody AnalysisRequest request) {
        var wing = new CantileverWing(request.semiSpanM(), request.uniformLoadNPerM(),
                request.youngModulusPa(), request.secondMomentM4());
        var geometry = new WingGeometry(request.semiSpanM(), request.rootChordM(), request.tipChordM(),
                valueOr(request.quarterChordSweepDeg(), 0), valueOr(request.trailingEdgeKinkSpanM(), 0));
        var result = calculator.analyze(wing, request.intervals() == null ? 100 : request.intervals());
        var profile = new AirfoilProfile(request.thicknessRatio() == null ? 0.12 : request.thicknessRatio());
        var structure = new WingStructure(Boolean.TRUE.equals(request.structureEnabled()),
                valueOr(request.frontSparRatio(), .20), valueOr(request.rearSparRatio(), .65),
                valueOr(request.ribSpacingM(), .5), valueOr(request.sparThicknessM(), .005), valueOr(request.ribThicknessM(), .005));
        structure.validateFor(geometry);
        return new AnalysisResponse(1, "SI", wing,
                new Geometry(geometry.semiSpanM(), geometry.rootChordM(), geometry.tipChordM(),
                        geometry.fullSpanM(), geometry.areaM2(), geometry.aspectRatio(), geometry.taperRatio(),
                        geometry.quarterChordSweepDeg(), geometry.trailingEdgeKinkSpanM(), geometry.planformSections()),
                new Summary(result.root().shearN(), result.root().bendingMomentNm(), result.tip().deflectionM()),
                result.sections(), new Airfoil("NACA00", profile.thicknessRatio(), "closed", profile.contour()),
                new Structure(structure, structure.ribStationsM(wing.semiSpanM()),
                        structure.enabled() ? structure.actualPitchM(wing.semiSpanM()) : 0),
                List.of("Fixed root and free tip", "Static uniform transverse load",
                        "Constant Young's modulus and second moment of area", "Small-deflection Euler-Bernoulli bending",
                        "Planform chords do not determine the equivalent beam stiffness",
                        "No torsion, buckling, fatigue or certification assessment"));
    }

    public record Summary(double rootShearN, double rootMomentNm, double tipDeflectionM) { }
    private static double valueOr(Double value, double fallback) { return value == null ? fallback : value; }
    public record Structure(WingStructure parameters, List<Double> ribStationsM, double actualRibPitchM) { }
    public record Geometry(double semiSpanM, double rootChordM, double tipChordM, double fullSpanM,
                           double areaM2, double aspectRatio, double taperRatio, double quarterChordSweepDeg,
                           double trailingEdgeKinkSpanM, List<WingGeometry.PlanformSection> planformSections) { }
    public record AnalysisResponse(int schemaVersion, String units, CantileverWing beam, Geometry geometry,
                                   Summary summary, List<SectionResult> sections, Airfoil airfoil, Structure structure, List<String> assumptions) { }
    public record Airfoil(String family, double thicknessRatio, String trailingEdge,
                          List<AirfoilProfile.Point> contour) { }
}
