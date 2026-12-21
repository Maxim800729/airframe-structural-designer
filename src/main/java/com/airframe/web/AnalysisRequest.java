package com.airframe.web;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Positive;

public record AnalysisRequest(
        @NotNull @Positive Double semiSpanM,
        @NotNull Double uniformLoadNPerM,
        @NotNull @Positive Double youngModulusPa,
        @NotNull @Positive Double secondMomentM4,
        @NotNull @Positive Double rootChordM,
        @NotNull @Positive Double tipChordM,
        @Min(1) @Max(1000) Integer intervals) {
}
