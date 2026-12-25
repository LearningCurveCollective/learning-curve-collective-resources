# From Growth to Rotation

This section contains a series of five sheets developed by Learning Curve Collective.

The series follows one question from compound interest to the number e, and on toward rotation and Euler's formula. Each sheet reaches its results through figures to explore and questions to answer first. Every theorem is then stated, and its proof sits directly below it, step by step.

Sheets in this folder:

- `Growth-to-Rotation-1-Exponential-Growth-and-the-Number-e.html`: growth by a fixed amount against growth by a fixed percent, and why equal steps in time multiply the amount by equal factors (doubling time); a year compounded in n periods, the sequence (1 + 1/n)^n proved to rise and stay below 3, the number e as its ceiling, and e^r for a yearly rate r; the slope of y = a^x as its height times a constant; the base for which that constant is 1, the proof that e^x is its own derivative, and the natural logarithm as the slope constant; and the proof that the rule f' = kf with a starting value C has one solution, C e^(kx).
- `Growth-to-Rotation-2-Imaginary-Numbers-and-the-Geometry-of-Multiplication.html`: a cubic equation whose real solution is reached only by computing with a number whose square is -1, and the arithmetic of the numbers a + bi; the powers of i and their cycle of four; complex numbers as points of a plane, where adding a number is a shift and the modulus is a distance; multiplying by i as a quarter turn, which explains the cycle; and the proof that multiplying complex numbers multiplies their lengths and adds their angles, with the turn numbers T(θ) = cos θ + i sin θ and the angle sum formulas.
- `Growth-to-Rotation-3-Discovering-Eulers-Formula.html`: radians, and the proof that the arc lies between the height and the tangent segment, so that the sine of a small angle divided by the angle approaches 1; the velocity of a point that turns on the unit circle, which is i times its position; the rule f' = i f followed in steps, the proof that (1 + i theta / n)^n approaches cos theta + i sin theta, and the proof that the rule and a starting value fix one function; the definition of e^(i theta) by that rule, Euler's formula as a theorem, the special values and the polar form; De Moivre's formula by induction, e^(a + bi), and the spirals of the rule f' = kf for a complex rate k. The infinite sums are an extra-depth part that links the Maclaurin sheet.

Sheets 4 and 5 are planned.

The sources and the checker for each sheet are in `_build/growth-to-rotation/`.
