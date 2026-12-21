package com.airframe.calculator;

import com.airframe.model.AnalysisResult;
import com.airframe.model.CantileverWing;
import com.airframe.model.SectionResult;
import java.util.ArrayList;
import java.util.Objects;

/** Closed-form response to a signed uniform transverse load; no CAD dependencies. */
public final class WingCalculator {
    public SectionResult at(CantileverWing wing, double positionM) {
        Objects.requireNonNull(wing, "wing");
        double length = wing.semiSpanM();
        if (!Double.isFinite(positionM) || positionM < 0 || positionM > length) {
            throw new IllegalArgumentException("Position must be within [0, semi-span]");
        }
        double q = wing.uniformLoadNPerM();
        if (q == 0) return new SectionResult(positionM, 0, 0, 0);
        // Normalized coordinates avoid subtracting dimensional fourth-order terms.
        double r = positionM / length;
        double remaining = length - positionM;
        double shear = q * remaining;
        double moment = shear * remaining / 2;
        double tipDeflection = (q / wing.flexuralRigidityNm2())
                * length * length * length * length / 8;
        double displacement = tipDeflection * r * r * (6 - 4 * r + r * r) / 3;
        if (!Double.isFinite(shear) || !Double.isFinite(moment) || !Double.isFinite(displacement)) {
            throw new IllegalArgumentException("Input magnitudes exceed the supported numeric range");
        }
        return new SectionResult(positionM, shear, moment, displacement);
    }

    public AnalysisResult analyze(CantileverWing wing, int intervals) {
        Objects.requireNonNull(wing, "wing");
        if (intervals < 1 || intervals > 10_000) {
            throw new IllegalArgumentException("Intervals must be between 1 and 10000");
        }
        var sections = new ArrayList<SectionResult>(intervals + 1);
        for (int i = 0; i <= intervals; i++) {
            sections.add(at(wing, wing.semiSpanM() * ((double) i / intervals)));
        }
        return new AnalysisResult(sections);
    }
}
