# Number Theory Resources

This section contains number theory learning materials developed by Learning Curve Collective.

The sheets form a series that starts with modular arithmetic and builds toward the mathematics behind public-key cryptography. Each sheet states its definitions and theorems, proves its main results step by step, and follows them with worked examples and practice.

Sheets in this folder:

- `Number-Theory-1-Modular-Arithmetic.html`: congruence, the division algorithm, residue classes, and arithmetic modulo n.
- `Number-Theory-2-GCD-and-the-Euclidean-Algorithm.html`: the greatest common divisor by listing divisors, by prime factorization and by the Euclidean algorithm, with a comparison of how the methods scale as the numbers grow.
- `Number-Theory-3-Bezouts-Identity-and-the-Extended-Euclidean-Algorithm.html`: linear combinations, Bézout's identity (proved by induction and by well-ordering), the extended Euclidean algorithm, when ax + by = c has integer solutions and all of them, Euclid's lemma and unique factorization.
- `Number-Theory-4-Primes-and-Unique-Factorization.html`: primes and composites, the square-root test and the sieve of Eratosthenes, Euclid's proof that there are infinitely many primes, Euclid's lemma, the fundamental theorem of arithmetic proved in full, and what the exponents give: the divisor test, the number of divisors, the GCD and LCM, and a proof that the square root of 2 is irrational.
- `Number-Theory-5-Modular-Inverses-and-Prime-Moduli.html`: division modulo n: which classes have an inverse (exactly those coprime to the modulus, by Bézout's identity), the extended Euclidean algorithm as the way to find one, cancelling in congruences, linear congruences with their g solutions or none, units and zero divisors, why every nonzero class is a unit exactly when the modulus is prime, the two square roots of 1 modulo a prime, and Wilson's theorem.
- `Number-Theory-6-Eulers-Totient-Function.html`: counting the units modulo n: the definition of φ(n), the formulas for a prime, a prime power and a product of two primes proved by counting, the product formula and the rule for coprime parts (stated here, proved in Sheet 8), why φ(n) is even for n ≥ 3, sorting 1 to n by the GCD with n, Gauss's sum over the divisors of n, and why n and φ(n) together reveal the two primes behind an RSA modulus.
- `Number-Theory-7-Fermats-Little-Theorem-and-Eulers-Theorem.html`: what the count φ(n) does: multiplying the units by a unit rearranges them, which proves Fermat's little theorem and Euler's theorem; the inverse as a power, reducing an exponent modulo φ(n), the order of a unit and why it divides φ(n), square and multiply for large powers, the Fermat test with pseudoprimes and the Carmichael number 561, and a toy RSA round trip.
- `Number-Theory-8-The-Chinese-Remainder-Theorem.html`: one number described by its remainders: two congruences with coprime moduli have one solution modulo the product (the Chinese remainder theorem), found by substitution or by a formula with two inverses; three or more moduli, two moduli with a shared factor (the GCD decides whether a solution exists, the LCM is the new modulus), the proof that φ(mn) = φ(m)φ(n) for coprime m and n and the product formula for φ(n), and uses: a large power one prime-power modulus at a time, and the faster RSA decryption.

Each sheet is generated from the source parts in `_build/number-theory/`. Fix content there and rebuild; do not hand-edit the HTML.
