package com.airframe.model;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class AirfoilProfileTest {
    @Test void closedSymmetricProfileMatchesReferenceOrdinate() {
        var profile = new AirfoilProfile(.12);
        assertEquals(.06000706039397028, profile.halfThickness(.3), 1e-12);
        var points = profile.contour();
        assertEquals(161, points.size());
        assertEquals(points.getFirst(), points.getLast());
        assertEquals(0, points.get(80).zOverChord());
        for (int i = 0; i <= 80; i++) {
            assertEquals(points.get(i).xOverChord(), points.get(160-i).xOverChord(), 1e-15);
            assertEquals(points.get(i).zOverChord(), -points.get(160-i).zOverChord(), 1e-15);
        }
        assertEquals(.12, 2 * points.stream().mapToDouble(AirfoilProfile.Point::zOverChord).max().orElseThrow(), .0002);
    }

    @Test void thicknessScalesAndInvalidRatiosAreRejected() {
        assertEquals(2 * new AirfoilProfile(.06).halfThickness(.5), new AirfoilProfile(.12).halfThickness(.5), 1e-15);
        for (double t : new double[]{0, .059, .241, Double.NaN, Double.POSITIVE_INFINITY}) {
            assertThrows(IllegalArgumentException.class, () -> new AirfoilProfile(t));
        }
    }
}
