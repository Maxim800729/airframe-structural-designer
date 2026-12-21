package com.airframe.model;

/** x runs from root to tip. Shear and moment are signed outboard load resultants. */
public record SectionResult(double positionM, double shearN,
                            double bendingMomentNm, double deflectionM) { }
