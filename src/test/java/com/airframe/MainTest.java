package com.airframe;

import java.io.ByteArrayOutputStream;
import java.io.PrintStream;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class MainTest {
    @Test void demoProducesReferenceResult() {
        var bytes = new ByteArrayOutputStream();
        assertEquals(0, Main.run(new String[0], new PrintStream(bytes), System.err));
        String output = bytes.toString();
        assertTrue(output.contains("Root moment demand: 12500.000 N*m"));
        assertTrue(output.contains("Tip deflection: 0.013951 m"));
    }

    @Test void invalidInputReturnsFailureWithoutPrintingResults() {
        var output = new ByteArrayOutputStream();
        var error = new ByteArrayOutputStream();
        assertEquals(2, Main.run(new String[]{"-5", "1000", "70e9", "8e-5"},
                new PrintStream(output), new PrintStream(error)));
        assertEquals("", output.toString());
        assertTrue(error.toString().contains("Invalid input:"));
    }
}
