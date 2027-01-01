package com.airframe.web;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Positive;
import jakarta.validation.constraints.DecimalMin;
import jakarta.validation.constraints.DecimalMax;

public record AnalysisRequest(
        @NotNull @Positive Double semiSpanM,
        @NotNull Double uniformLoadNPerM,
        @NotNull @Positive Double youngModulusPa,
        @NotNull @Positive Double secondMomentM4,
        @NotNull @Positive Double rootChordM,
        @NotNull @Positive Double tipChordM,
        @DecimalMin("0.06") @DecimalMax("0.24") Double thicknessRatio,
        @DecimalMin("-45") @DecimalMax("45") Double quarterChordSweepDeg,
        @DecimalMin("0") Double trailingEdgeKinkSpanM,
        Boolean structureEnabled,
        Double frontSparRatio, Double rearSparRatio, Double ribSpacingM,
        Double sparThicknessM, Double ribThicknessM,
        @Min(1) @Max(1000) Integer intervals) {
}
