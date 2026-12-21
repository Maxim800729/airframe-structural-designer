package com.airframe.model;

import java.util.ArrayList;
import java.util.List;

/** Symmetric NACA four-digit thickness law, using a closed trailing edge. */
public record AirfoilProfile(double thicknessRatio) {
    public AirfoilProfile {
        if (!Double.isFinite(thicknessRatio) || thicknessRatio < 0.06 || thicknessRatio > 0.24) {
            throw new IllegalArgumentException("Airfoil thickness ratio must be between 0.06 and 0.24");
        }
    }

    public double halfThickness(double x) {
        if (!Double.isFinite(x) || x < 0 || x > 1) {
            throw new IllegalArgumentException("Normalized chord position must be between 0 and 1");
        }
        if (x == 0 || x == 1) return 0;
        return 5 * thicknessRatio * (0.2969 * Math.sqrt(x) - 0.1260 * x
                - 0.3516 * x * x + 0.2843 * x * x * x - 0.1036 * x * x * x * x);
    }

    public List<Point> contour() {
        var points = new ArrayList<Point>();
        for (int i = 0; i <= 80; i++) {
            double x = (1 - Math.cos(Math.PI * i / 80)) / 2;
            points.add(new Point(x, halfThickness(x)));
        }
        for (int i = 79; i >= 0; i--) {
            double x = (1 - Math.cos(Math.PI * i / 80)) / 2;
            points.add(new Point(x, x == 0 ? 0 : -halfThickness(x)));
        }
        return List.copyOf(points);
    }

    public record Point(double xOverChord, double zOverChord) { }
}
