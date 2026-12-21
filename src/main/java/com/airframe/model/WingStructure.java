package com.airframe.model;

import java.util.ArrayList;
import java.util.List;

/** Geometry layout only. Does not determine the equivalent beam stiffness. */
public record WingStructure(boolean enabled, double frontSparRatio, double rearSparRatio,
                            double ribSpacingM, double sparThicknessM, double ribThicknessM) {
    public WingStructure {
        for (double v : new double[]{frontSparRatio, rearSparRatio, ribSpacingM, sparThicknessM, ribThicknessM}) {
            if (!Double.isFinite(v)) throw new IllegalArgumentException("Structure parameters must be finite");
        }
        if (frontSparRatio < .05 || rearSparRatio > .95 || rearSparRatio - frontSparRatio < .05 - 1e-12) {
            throw new IllegalArgumentException("Spars must lie between 5% and 95% chord, at least 5% chord apart");
        }
        if (ribSpacingM < .05 || ribSpacingM > 5 || sparThicknessM < .001 || sparThicknessM > .05
                || ribThicknessM < .001 || ribThicknessM > .05) {
            throw new IllegalArgumentException("Rib pitch must be 0.05..5 m and wall thicknesses 0.001..0.05 m");
        }
    }

    public void validateFor(WingGeometry geometry) {
        if (!enabled) return;
        if (Math.ceil(geometry.semiSpanM() / ribSpacingM) > 100) {
            throw new IllegalArgumentException("Choose a larger rib pitch: at most 201 ribs are supported");
        }
        if (sparThicknessM > .02 * Math.min(geometry.rootChordM(), geometry.tipChordM())) {
            throw new IllegalArgumentException("Spar wall exceeds 2% of the smallest chord");
        }
        if (ribThicknessM > .1 * Math.min(actualPitchM(geometry.semiSpanM()), geometry.semiSpanM())) {
            throw new IllegalArgumentException("Rib thickness exceeds 10% of the actual rib pitch");
        }
    }

    public double actualPitchM(double semiSpanM) { return semiSpanM / Math.ceil(semiSpanM / ribSpacingM); }

    public List<Double> ribStationsM(double semiSpanM) {
        if (!enabled) return List.of();
        int bays = (int) Math.ceil(semiSpanM / ribSpacingM);
        if (bays < 1 || bays > 100) throw new IllegalArgumentException("Unsupported rib count");
        var stations = new ArrayList<Double>();
        for (int i = -bays; i <= bays; i++) stations.add(i * (semiSpanM / bays));
        return List.copyOf(stations);
    }
}
