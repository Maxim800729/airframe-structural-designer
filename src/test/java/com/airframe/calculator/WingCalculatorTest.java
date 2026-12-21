package com.airframe.calculator;

import com.airframe.model.CantileverWing;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import static org.junit.jupiter.api.Assertions.*;

class WingCalculatorTest {
    private final WingCalculator calculator = new WingCalculator();
    private final CantileverWing wing = new CantileverWing(2, 10, 100, 0.2);

    @Test void rootDemandsBalanceAppliedForceAndMoment() {
        var root = calculator.at(wing, 0);
        assertEquals(20, root.shearN(), 1e-12);
        assertEquals(20, root.bendingMomentNm(), 1e-12);
        assertEquals(0, root.deflectionM());
    }

    @Test void freeTipHasZeroSectionLoadsAndKnownDisplacement() {
        var tip = calculator.at(wing, 2);
        assertEquals(0, tip.shearN());
        assertEquals(0, tip.bendingMomentNm());
        assertEquals(1, tip.deflectionM(), 1e-12);
    }

    @Test void displacementMatchesIndependentIntegrationOfCurvature() {
        // y(x) = integral_0^x (x-t) M(t)/(EI) dt, Simpson integration.
        for (double x : new double[]{0.1, 0.5, 1, 1.5, 2}) {
            int n = 100;
            double h = x / n;
            double integral = 0;
            for (int i = 0; i <= n; i++) {
                double t = i * h;
                double outboardLength = 2 - t;
                double curvature = (10 * outboardLength) * (outboardLength / 2) / 20;
                int weight = (i == 0 || i == n) ? 1 : (i % 2 == 0 ? 2 : 4);
                integral += weight * (x - t) * curvature;
            }
            assertEquals(integral * h / 3, calculator.at(wing, x).deflectionM(), 1e-12);
        }
    }

    @Test void doublingSpanMultipliesTipDisplacementBySixteen() {
        var longer = new CantileverWing(4, 10, 100, 0.2);
        assertEquals(16, calculator.at(longer, 4).deflectionM(), 1e-12);
    }

    @Test void reversingLoadReversesAllResponseSigns() {
        var reverse = new CantileverWing(2, -10, 100, 0.2);
        var forwardResult = calculator.at(wing, 1);
        var reverseResult = calculator.at(reverse, 1);
        assertEquals(-forwardResult.shearN(), reverseResult.shearN());
        assertEquals(-forwardResult.bendingMomentNm(), reverseResult.bendingMomentNm());
        assertEquals(-forwardResult.deflectionM(), reverseResult.deflectionM());
    }

    @Test void doublingStiffnessHalvesDisplacement() {
        var stiffer = new CantileverWing(2, 10, 200, 0.2);
        assertEquals(0.5, calculator.at(stiffer, 2).deflectionM(), 1e-12);
    }

    @Test void zeroLoadProducesZeroResponse() {
        var unloaded = new CantileverWing(2, 0, 100, 0.2);
        for (var section : calculator.analyze(unloaded, 10).sections()) {
            assertEquals(0, section.shearN());
            assertEquals(0, section.bendingMomentNm());
            assertEquals(0, section.deflectionM());
        }
    }

    @Test void sampledResultsContainBothEndpointsAndAreImmutable() {
        var result = calculator.analyze(wing, 10);
        assertEquals(11, result.sections().size());
        assertEquals(0, result.root().positionM());
        assertEquals(2, result.tip().positionM());
        assertThrows(UnsupportedOperationException.class, () -> result.sections().clear());
    }

    @ParameterizedTest @ValueSource(doubles = {-1, 0, Double.NaN, Double.POSITIVE_INFINITY})
    void rejectsInvalidPhysicalProperties(double invalid) {
        assertThrows(IllegalArgumentException.class, () -> new CantileverWing(invalid, 10, 100, 0.2));
        assertThrows(IllegalArgumentException.class, () -> new CantileverWing(2, 10, invalid, 0.2));
        assertThrows(IllegalArgumentException.class, () -> new CantileverWing(2, 10, 100, invalid));
    }

    @Test void rejectsInvalidLoadsStationsAndSampling() {
        assertThrows(IllegalArgumentException.class, () -> new CantileverWing(2, Double.NaN, 100, 0.2));
        assertThrows(IllegalArgumentException.class, () -> new CantileverWing(2, Double.POSITIVE_INFINITY, 100, 0.2));
        for (double x : new double[]{-1, 3, Double.NaN, Double.POSITIVE_INFINITY}) {
            assertThrows(IllegalArgumentException.class, () -> calculator.at(wing, x));
        }
        assertThrows(IllegalArgumentException.class, () -> calculator.analyze(wing, 0));
        assertThrows(IllegalArgumentException.class, () -> calculator.analyze(wing, 10001));
    }

    @Test void rejectsOverflowInsteadOfReturningInfinity() {
        assertThrows(IllegalArgumentException.class, () -> new CantileverWing(2, 10, Double.MAX_VALUE, 2));
        var extreme = new CantileverWing(1e100, 10, 100, 0.2);
        assertThrows(IllegalArgumentException.class, () -> calculator.at(extreme, 1e100));
    }
}
