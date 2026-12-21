package com.airframe.model;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class WingStructureTest {
    private WingStructure reference() { return new WingStructure(true, .2, .65, .5, .005, .005); }

    @Test void twelveMetreWingHasOneRootRibAndTwentyFiveStations() {
        var s = reference();
        s.validateFor(new WingGeometry(6, 1.8, .9));
        var stations = s.ribStationsM(6);
        assertEquals(25, stations.size());
        assertEquals(-6, stations.getFirst());
        assertEquals(6, stations.getLast());
        assertEquals(1, stations.stream().filter(x -> x == 0).count());
        assertEquals(.5, s.actualPitchM(6));
    }

    @Test void nonIntegralSpanUsesEqualBaysBelowMaximumPitch() {
        var s = reference();
        var stations = s.ribStationsM(5.2);
        assertEquals(23, stations.size());
        assertEquals(5.2/11, s.actualPitchM(5.2), 1e-12);
        for (int i=1; i<stations.size(); i++) assertEquals(5.2/11, stations.get(i)-stations.get(i-1), 1e-12);
    }

    @Test void rejectsCrossedSparsExcessiveCountsAndOversizedWalls() {
        assertThrows(IllegalArgumentException.class, () -> new WingStructure(true,.7,.2,.5,.005,.005));
        assertThrows(IllegalArgumentException.class, () -> reference().validateFor(new WingGeometry(100,1.8,.9)));
        assertThrows(IllegalArgumentException.class, () -> reference().validateFor(new WingGeometry(6,.1,.1)));
        assertTrue(new WingStructure(false,.2,.65,.5,.005,.005).ribStationsM(6).isEmpty());
    }
}
