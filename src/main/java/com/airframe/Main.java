package com.airframe;

import com.airframe.calculator.WingCalculator;
import com.airframe.model.CantileverWing;
import java.io.PrintStream;
import java.util.Locale;

public final class Main {
    private Main() { }

    public static void main(String[] args) {
        System.exit(run(args, System.out, System.err));
    }

    static int run(String[] args, PrintStream out, PrintStream err) {
        if (args.length == 1 && args[0].equals("--help")) {
            usage(out);
            return 0;
        }
        if (args.length != 0 && args.length != 4) {
            usage(err);
            return 2;
        }
        try {
            var wing = args.length == 0
                    ? new CantileverWing(5, 1000, 70e9, 8e-5)
                    : new CantileverWing(Double.parseDouble(args[0]), Double.parseDouble(args[1]),
                            Double.parseDouble(args[2]), Double.parseDouble(args[3]));
            var result = new WingCalculator().analyze(wing, 10);
            out.println("Airframe Structural Designer | Uniform-load cantilever model");
            out.printf(Locale.ROOT, "Semi-span: %.3f m | Load: %.3f N/m | E: %.6g Pa | I: %.6g m^4%n",
                    wing.semiSpanM(), wing.uniformLoadNPerM(), wing.youngModulusPa(), wing.secondMomentM4());
            out.printf(Locale.ROOT, "Root shear demand: %.3f N%nRoot moment demand: %.3f N*m%nTip deflection: %.6f m%n",
                    result.root().shearN(), result.root().bendingMomentNm(), result.tip().deflectionM());
            out.println("x_m,shear_N,bending_moment_Nm,deflection_m");
            for (var section : result.sections()) {
                out.printf(Locale.ROOT, "%.6f,%.6f,%.6f,%.9f%n", section.positionM(), section.shearN(),
                        section.bendingMomentNm(), section.deflectionM());
            }
            out.println("Assumptions: constant E*I; small deflections; fixed root; free tip; uniform load.");
            return 0;
        } catch (IllegalArgumentException exception) {
            err.println("Invalid input: " + exception.getMessage());
            return 2;
        }
    }

    private static void usage(PrintStream out) {
        out.println("Usage: java -jar airframe-structural-designer-0.2.0-SNAPSHOT.jar --cli [L q E I]");
        out.println("L: semi-span in m; q: signed uniform load in N/m; E: Pa; I: m^4.");
        out.println("No arguments runs the demonstration. Use a dot as decimal separator.");
    }
}
