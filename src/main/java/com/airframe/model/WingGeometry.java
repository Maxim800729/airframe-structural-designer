package com.airframe.model;

import java.util.List;

/** Symmetric planform. Aft offsets are positive; NX maps them to negative X. */
public record WingGeometry(double semiSpanM, double rootChordM, double tipChordM,
                           double quarterChordSweepDeg, double trailingEdgeKinkSpanM) {
    public WingGeometry(double semiSpanM, double rootChordM, double tipChordM) {
        this(semiSpanM, rootChordM, tipChordM, 0, 0);
    }

    public WingGeometry {
        for (double value : new double[]{semiSpanM, rootChordM, tipChordM}) {
            if (!Double.isFinite(value) || value <= 0)
                throw new IllegalArgumentException("Span and chords must be finite and positive");
        }
        if (!Double.isFinite(quarterChordSweepDeg) || Math.abs(quarterChordSweepDeg) > 45)
            throw new IllegalArgumentException("Quarter-chord sweep must be between -45 and 45 degrees");
        if (!Double.isFinite(trailingEdgeKinkSpanM) || (trailingEdgeKinkSpanM != 0
                && (trailingEdgeKinkSpanM < .05 || trailingEdgeKinkSpanM > semiSpanM-.05)))
            throw new IllegalArgumentException("Kink must be at least 0.05 m from root and tip, or zero to disable");
        var stations = sectionsFor(semiSpanM, rootChordM, tipChordM, quarterChordSweepDeg, trailingEdgeKinkSpanM);
        double span = 2*semiSpanM, area = areaOf(stations);
        for (double value : new double[]{span, area, (span/area)*span, tipChordM/rootChordM}) {
            if (!Double.isFinite(value) || value <= 0)
                throw new IllegalArgumentException("Geometry exceeds the supported numeric range");
        }
        if (stations.stream().anyMatch(s -> !Double.isFinite(s.leadingEdgeAftM())))
            throw new IllegalArgumentException("Geometry exceeds the supported numeric range");
    }

    public record PlanformSection(double spanM, double chordM, double leadingEdgeAftM) { }

    private static List<PlanformSection> sectionsFor(double span, double root, double tip, double sweep, double kink) {
        double tangent = Math.tan(Math.toRadians(sweep));
        if (kink == 0) return List.of(new PlanformSection(0, root, 0),
                new PlanformSection(span, tip, .25*(root-tip)+span*tangent));
        double slope = ((span-kink)*tangent+.25*(root-tip))/(span-.75*kink);
        double kinkChord = root-kink*slope;
        if (!Double.isFinite(kinkChord) || kinkChord < .01)
            throw new IllegalArgumentException("Kink chord must be at least 0.01 m; adjust kink position or sweep");
        return List.of(new PlanformSection(0, root, 0), new PlanformSection(kink, kinkChord, kink*slope),
                new PlanformSection(span, tip, span*slope));
    }

    private static double areaOf(List<PlanformSection> sections) {
        double area = 0;
        for (int i=1; i<sections.size(); i++) {
            var a=sections.get(i-1); var b=sections.get(i);
            area += (b.spanM()-a.spanM())*(a.chordM()+b.chordM());
        }
        return area;
    }

    public List<PlanformSection> planformSections() {
        return sectionsFor(semiSpanM, rootChordM, tipChordM, quarterChordSweepDeg, trailingEdgeKinkSpanM);
    }
    public double minimumChordM() { return planformSections().stream().mapToDouble(PlanformSection::chordM).min().orElseThrow(); }
    public double fullSpanM() { return 2*semiSpanM; }
    public double areaM2() { return areaOf(planformSections()); }
    public double aspectRatio() { return (fullSpanM()/areaM2())*fullSpanM(); }
    public double taperRatio() { return tipChordM/rootChordM; }
}
