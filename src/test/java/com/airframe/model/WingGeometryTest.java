package com.airframe.model;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class WingGeometryTest {
    @Test void symmetricTrapezoidHasKnownAreaAndRatios() {
        var geometry = new WingGeometry(5, 1.8, 0.9);
        assertEquals(10, geometry.fullSpanM());
        assertEquals(13.5, geometry.areaM2(), 1e-12);
        assertEquals(100.0 / 13.5, geometry.aspectRatio(), 1e-12);
        assertEquals(0.5, geometry.taperRatio(), 1e-12);
    }

    @Test void rectangularWingReducesToSpanTimesChord() {
        var geometry = new WingGeometry(4, 2, 2);
        assertEquals(16, geometry.areaM2());
        assertEquals(4, geometry.aspectRatio());
        assertEquals(1, geometry.taperRatio());
    }

    @Test void invalidGeometryAndOverflowAreRejected() {
        for (double bad : new double[]{0, -1, Double.NaN, Double.POSITIVE_INFINITY}) {
            assertThrows(IllegalArgumentException.class, () -> new WingGeometry(bad, 2, 1));
            assertThrows(IllegalArgumentException.class, () -> new WingGeometry(5, bad, 1));
            assertThrows(IllegalArgumentException.class, () -> new WingGeometry(5, 2, bad));
        }
        assertThrows(IllegalArgumentException.class, () -> new WingGeometry(Double.MAX_VALUE, 2, 1));
    }
}
