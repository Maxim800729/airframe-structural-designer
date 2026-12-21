package com.airframe.model;

import java.util.List;

public record AnalysisResult(List<SectionResult> sections) {
    public AnalysisResult {
        sections = List.copyOf(sections);
        if (sections.size() < 2) {
            throw new IllegalArgumentException("At least root and tip results are required");
        }
    }

    public SectionResult root() { return sections.getFirst(); }
    public SectionResult tip() { return sections.getLast(); }
}
