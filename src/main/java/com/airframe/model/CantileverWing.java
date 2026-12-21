package com.airframe.model;

/** One semi-wing idealized as a straight, prismatic Euler-Bernoulli beam. All units are SI. */
public record CantileverWing(double semiSpanM, double uniformLoadNPerM,
                             double youngModulusPa, double secondMomentM4) {
    public CantileverWing {
        requirePositiveFinite(semiSpanM, "Semi-span (m)");
        requirePositiveFinite(youngModulusPa, "Young's modulus (Pa)");
        requirePositiveFinite(secondMomentM4, "Second moment of area (m^4)");
        if (!Double.isFinite(uniformLoadNPerM)) {
            throw new IllegalArgumentException("Uniform load (N/m) must be finite");
        }
        double stiffness = youngModulusPa * secondMomentM4;
        if (!Double.isFinite(stiffness) || stiffness <= 0) {
            throw new IllegalArgumentException("Flexural rigidity E*I must be finite and positive");
        }
    }

    private static void requirePositiveFinite(double value, String name) {
        if (!Double.isFinite(value) || value <= 0) {
            throw new IllegalArgumentException(name + " must be finite and positive");
        }
    }

    public double flexuralRigidityNm2() {
        return youngModulusPa * secondMomentM4;
    }
}
