package com.airframe.model;

/** Symmetric trapezoid, aligned at zero quarter-chord sweep by CAD and UI. Separate from beam stiffness. */
public record WingGeometry(double semiSpanM, double rootChordM, double tipChordM) {
    public WingGeometry {
        for (double value : new double[]{semiSpanM, rootChordM, tipChordM}) {
            if (!Double.isFinite(value) || value <= 0) {
                throw new IllegalArgumentException("Span and chords must be finite and positive");
            }
        }
        double span = 2 * semiSpanM;
        double area = semiSpanM * rootChordM + semiSpanM * tipChordM;
        double aspect = (span / area) * span;
        double taper = tipChordM / rootChordM;
        for (double value : new double[]{span, area, aspect, taper}) {
            if (!Double.isFinite(value) || value <= 0) {
                throw new IllegalArgumentException("Geometry exceeds the supported numeric range");
            }
        }
    }

    public double fullSpanM() { return 2 * semiSpanM; }
    public double areaM2() { return semiSpanM * rootChordM + semiSpanM * tipChordM; }
    public double aspectRatio() { return (fullSpanM() / areaM2()) * fullSpanM(); }
    public double taperRatio() { return tipChordM / rootChordM; }
}
