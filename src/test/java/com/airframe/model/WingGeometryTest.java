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

    @Test void kinkMatchesTheNxReferenceAndIntegratesBothPanels() {
        var wing = new WingGeometry(6, 2.4, .9, 25, 1.5);
        var stations = wing.planformSections();
        assertEquals(3, stations.size());
        var a=stations.get(0); var b=stations.get(1); var c=stations.get(2);
        assertEquals(1.6389586271700018, b.chordM(), 1e-12);
        assertEquals(17.48375176302, wing.areaM2(), 1e-10);
        assertEquals(a.chordM()+a.leadingEdgeAftM(), b.chordM()+b.leadingEdgeAftM(), 1e-12);
        assertEquals(b.leadingEdgeAftM()/b.spanM(), c.leadingEdgeAftM()/c.spanM(), 1e-12);
        double quarterSlope = (c.leadingEdgeAftM()+.25*c.chordM()-b.leadingEdgeAftM()-.25*b.chordM())/(c.spanM()-b.spanM());
        assertEquals(25, Math.toDegrees(Math.atan(quarterSlope)), 1e-12);
    }

    @Test void sweepChangesOffsetsButNotTrapezoidArea() {
        var wing = new WingGeometry(6, 2.4, .9, 25, 0);
        assertEquals(19.8, wing.areaM2(), 1e-12);
        assertEquals(3.1728459489299917, wing.planformSections().getLast().leadingEdgeAftM(), 1e-12);
    }

    @Test void invalidSweepKinkAndUnbuildableKinkChordAreRejected() {
        assertThrows(IllegalArgumentException.class, () -> new WingGeometry(6, 2.4, .9, 46, 0));
        assertThrows(IllegalArgumentException.class, () -> new WingGeometry(6, 2.4, .9, 25, 6));
        assertThrows(IllegalArgumentException.class, () -> new WingGeometry(6, 2.4, .9, 25, Double.NaN));
        assertThrows(IllegalArgumentException.class, () -> new WingGeometry(6, .1, .1, 45, 5.9));
    }
}
