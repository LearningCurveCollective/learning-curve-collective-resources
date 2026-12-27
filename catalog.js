/* Open Learning resource catalog. Edit this file to add or retitle a resource; index.html renders from it.
   builds_on lists the ids of sheets a resource assumes you already know; the page shows them as "Builds on" and the reverse as "Leads to".
   "hidden": true on a resource keeps the file and this record but leaves the sheet off every page until the flag is removed.
   An area with "layout": "guided" renders as a walkthrough: tiles to pick a subject, then that subject's "steps" (name, blurb,
   optional ids of sheets filed elsewhere) as numbered groups of cards; each sheet's "topic" names the step it belongs to.
   A step may also carry "groups" (name, optional blurb): sub-headings inside the step, shown in the order listed; a sheet
   joins one with "group", and sheets in the step with no group follow below them.
   "variants" on a resource, keyed by subject, gives a link suffix and note to use when that sheet is shown in that subject's
   section (the test-day playbook opens with ?test=act from the ACT section, ?test=sat from SAT & PSAT).
   "step_start" on a subject sets the number of its first step (SAT & PSAT counts from 0: the diagnostic). */
window.OPEN_LEARNING_CATALOG = {
 "site": {
  "name": "Open Learning",
  "by": "Learning Curve Collective",
  "base": "https://learningcurvecollective.github.io/learning-curve-collective-resources/",
  "home": "https://learningcurvecollective.com",
  "description": "A growing collection of free, interactive learning resources informed by rigorous academic curricula and designed to make challenging concepts accessible to every learner.",
  "updated": "2026-11-20"
 },
 "levels": [
  "Foundations",
  "High School",
  "Advanced High School",
  "College",
  "Advanced College",
  "Graduate"
 ],
 "formats": [
  "Cheat sheet",
  "Diagnostic",
  "Evaluation",
  "Interactive worksheet",
  "Organizer",
  "Playbook",
  "Practice set",
  "Practice test",
  "Step-through",
  "Study guide",
  "Study sheet",
  "Walkthrough"
 ],
 "areas": [
  {
   "key": "math",
   "name": "Mathematics",
   "page": "math.html",
   "blurb": "Courses from algebra through calculus, statistics, and machine learning, plus explorations like number theory, listed in the order you meet them.",
   "layout": "guided",
   "prompt": "Which course are you in?"
  },
  {
   "key": "test-prep",
   "name": "Test Prep",
   "page": "test-prep.html",
   "blurb": "Diagnostics, topic practice, full tests, and test-day playbooks built around the digital SAT, the ACT, and the GRE.",
   "layout": "guided",
   "prompt": "Which test are you preparing for?"
  },
  {
   "key": "econ",
   "name": "Economics",
   "page": "economics.html",
   "blurb": "Principles, intermediate microeconomics, public economics, and econometrics, in course order.",
   "layout": "guided",
   "prompt": "Where are you in the sequence?"
  },
  {
   "key": "science",
   "name": "Science",
   "page": "science.html",
   "blurb": "Interactive physics labs, chemistry and biology foundations, psychology, and clinical study sheets.",
   "layout": "guided",
   "prompt": "Which subject are you studying?"
  }
 ],
 "subjects": [
  {
   "key": "algebra-foundations",
   "name": "Algebra Foundations",
   "area": "math",
   "blurb": "The procedures of Algebra 1 and early Algebra 2, one sheet per topic: worked steps, common mistakes to check, and practice that checks your answers. Sheets are added as they are finished.",
   "tag": "AlgF",
   "steps": [
    {
     "name": "Numbers Algebra Runs On",
     "blurb": "Signed numbers, order of operations, and fraction operations."
    },
    {
     "name": "Expressions and Equations",
     "blurb": "Simplifying expressions, then solving equations and inequalities one move at a time."
    },
    {
     "name": "Lines and Systems",
     "blurb": "Slope, graphing and writing equations of lines, and systems of two equations."
    },
    {
     "name": "Exponents, Polynomials and Factoring",
     "blurb": "Exponent rules, polynomial operations, and factoring with the X method and the box method."
    },
    {
     "name": "Radicals, Quadratics and Functions",
     "blurb": "Radicals, completing the square, the quadratic formula, and function notation."
    },
    {
     "name": "Rational Expressions and Final Review",
     "blurb": "Rational expressions, radical and rational equations, and a final skills check."
    }
   ]
  },
  {
   "key": "algebra",
   "name": "Algebra",
   "area": "math",
   "blurb": "Foundations, functions, and symbolic reasoning.",
   "tag": "Alg",
   "steps": [
    {
     "name": "Foundations",
     "blurb": "Factoring, then solving systems and quadratics: the moves everything later assumes."
    },
    {
     "name": "Functions",
     "blurb": "Parent functions and their transformations, then polynomials and rational functions."
    },
    {
     "name": "Proofs",
     "blurb": "A full proof of the Rational Root Theorem, walked through step by step."
    }
   ]
  },
  {
   "key": "geometry",
   "name": "Geometry",
   "area": "math",
   "blurb": "Shapes, constructions, and spatial reasoning.",
   "tag": "Geo",
   "steps": [
    {
     "name": "Triangles",
     "blurb": "Drag a triangle's vertices and watch its four centers move."
    }
   ]
  },
  {
   "key": "precalc",
   "name": "Precalculus",
   "area": "math",
   "blurb": "The bridge from algebra to calculus.",
   "tag": "PreC",
   "steps": [
    {
     "name": "Functions & their graphs",
     "blurb": "Exponentials and logarithms, then the asymptotes of rational functions."
    },
    {
     "name": "Analytic geometry",
     "blurb": "Conic sections, then polar and parametric curves."
    },
    {
     "name": "Sequences",
     "blurb": "Arithmetic and geometric sequences, sigma notation, and series."
    }
   ]
  },
  {
   "key": "calculus",
   "name": "Calculus",
   "area": "math",
   "blurb": "Rates of change, integrals, and multivariable ideas.",
   "tag": "Calc",
   "steps": [
    {
     "name": "Limits & derivatives",
     "blurb": "From average to instantaneous rate of change, then every differentiation rule with practice."
    },
    {
     "name": "Applications of derivatives",
     "blurb": "Related rates, the existence theorems, derivative tests and justification, and optimization."
    },
    {
     "name": "Integration",
     "blurb": "Area under a curve and the techniques, volumes of revolution, moments and center of mass, and a convergence proof."
    },
    {
     "name": "Series",
     "blurb": "Maclaurin series and polynomial approximation."
    },
    {
     "name": "Multivariable",
     "blurb": "Gradients and directional derivatives, Lagrange multipliers, double and line integrals, and the road to gradient descent."
    }
   ]
  },
  {
   "key": "stats",
   "name": "Statistics",
   "area": "math",
   "blurb": "Describing data and reasoning about uncertainty.",
   "tag": "Stats",
   "steps": [
    {
     "name": "Descriptive statistics",
     "blurb": "Variance, standard deviation, standard error, covariance, and correlation, side by side."
    }
   ]
  },
  {
   "key": "machine-learning",
   "name": "Machine Learning & Data",
   "area": "math",
   "blurb": "Algorithms stepped through by hand, plus the math behind them.",
   "tag": "ML",
   "steps": [
    {
     "name": "Math & stats foundations",
     "blurb": "The probability, statistics, and matrix calculus results everything else leans on."
    },
    {
     "name": "Algorithms, step by step",
     "blurb": "Decision trees, neural networks, k-means, and EM, each run by hand on real data."
    },
    {
     "name": "Review",
     "blurb": "A nine-part study guide, how to read a training curve, and a deep learning exam review."
    }
   ]
  },
  {
   "key": "number-theory",
   "name": "Number Theory",
   "area": "math",
   "blurb": "Integers, remainders, and the mathematics behind cryptography.",
   "tag": "NT",
   "steps": [
    {
     "name": "Foundations",
     "blurb": "Congruence and arithmetic modulo n, the greatest common divisor and the Euclidean algorithm, Bézout's identity and the extended Euclidean algorithm, primes and unique factorization, modular inverses and prime moduli, Euler's totient function, Fermat's little theorem and Euler's theorem, the Chinese remainder theorem, the RSA cryptosystem, then probability in cryptography, with each main result proved step by step."
    }
   ]
  },
  {
   "key": "growth-to-rotation",
   "name": "From Growth to Rotation",
   "area": "math",
   "blurb": "From compound interest to the number e, and on toward rotation and Euler's formula.",
   "tag": "GR",
   "steps": [
    {
     "name": "Growth",
     "blurb": "Proportional growth, compounding and the number e, the slope of an exponential curve, the natural logarithm, and the rule that a function's rate of change is a constant times its value, each discovered with interactive figures and then proved step by step."
    },
    {
     "name": "Rotation",
     "blurb": "The number i, the cycle of its powers, complex numbers as points of a plane, and the proof that multiplying complex numbers multiplies their lengths and adds their angles, each discovered with interactive figures and then proved step by step."
    },
    {
     "name": "Euler's Formula",
     "blurb": "Radians, the velocity of a point that turns around the unit circle, the rule f' = if, and the proof that the two roads of the series meet in Euler's formula, each discovered with interactive figures and then proved step by step."
    }
   ]
  },
  {
   "key": "sat",
   "name": "SAT & PSAT",
   "area": "test-prep",
   "blurb": "Reading, writing, and math sheets built around the digital SAT.",
   "tag": "SAT",
   "steps": [
    {
     "name": "Take the diagnostic",
     "blurb": "Before anything else. Untimed, with Desmos built in; your results point you to the skill sheets worth your time."
    },
    {
     "name": "Know the test",
     "blurb": "The test-day playbook: how the test runs, what to bring, and the CLEAR pacing method. It opens set to the SAT; switch to PSAT inside."
    },
    {
     "name": "Reading & Writing",
     "blurb": "One question type per sheet: learn the method, then practice it with instant checking.",
     "groups": [
      {
       "name": "Grammar",
       "blurb": "Transitions, punctuation, verbs, pronouns and modifiers, with two mixed reviews along the way."
      },
      {
       "name": "Reading",
       "blurb": "Reading skills: student notes, main idea, text structure and purpose, and evidence, with a mixed review."
      },
      {
       "name": "Words in Context",
       "blurb": "The five-step method, then three sets of 40 vocabulary words with practice questions."
      }
     ]
    },
    {
     "name": "Math",
     "blurb": "Get fluent with Desmos first, learn the four strategies, then work the topic sheets in order.",
     "groups": [
      {
       "name": "Desmos",
       "blurb": "The built-in graphing calculator, in three sheets: core moves, the tilde, then mixed practice."
      },
      {
       "name": "Strategies",
       "blurb": "Four strategies that work across topics: pick a number, match the pattern, run a point through, and use the answer choices."
      },
      {
       "name": "Topic sheets",
       "blurb": "One topic per sheet: rules, worked examples, and SAT-style practice."
      }
     ]
    },
    {
     "name": "Full-length practice",
     "blurb": "A complete timed test once the skill sheets feel solid."
    },
    {
     "name": "The final 48 hours",
     "blurb": "Your test day checklist for the two days before: sleep, a final pass through your revision bank, what to bring, the morning, your strategy in the room, and your own two reminders."
    }
   ],
   "step_start": 0
  },
  {
   "key": "act",
   "name": "ACT",
   "area": "test-prep",
   "blurb": "Grammar, math, reading, and science practice for the ACT.",
   "tag": "ACT",
   "steps": [
    {
     "name": "Know the test",
     "blurb": "The test-day playbook, set to the ACT: how the test runs, what to bring, and the CLEAR pacing method.",
     "ids": [
      "test-prep--test-day-playbook-sat-psat-act"
     ]
    },
    {
     "name": "English",
     "blurb": "Transitions and sentence boundaries, the two highest-yield grammar skills."
    },
    {
     "name": "Math",
     "blurb": "Formula and concept reviews with interactive diagrams and a mixed review, then topic sheets with rules, worked examples, and ACT-style practice."
    },
    {
     "name": "Reading",
     "blurb": "One passage and its nine questions worked three ways, so you can find the order of work that suits you."
    },
    {
     "name": "Science",
     "blurb": "How to read passages, graphs, and tables fast, then the harder question types."
    },
    {
     "name": "The final 48 hours",
     "blurb": "Your test day checklist for the two days before, set to the ACT: sleep, a final pass through your revision bank, what to bring, the morning, your strategy in the room, and your own two reminders.",
     "ids": [
      "test-prep--final-48-hours-sat-psat-act"
     ]
    }
   ]
  },
  {
   "key": "gre",
   "name": "GRE",
   "area": "test-prep",
   "blurb": "Quant topic sheets, targeted practice sets, a full practice test, and the Issue essay.",
   "tag": "GRE",
   "steps": [
    {
     "name": "Start here",
     "blurb": "The 50 core Quant formulas, as a short list and as flash cards."
    },
    {
     "name": "Quant topic sheets",
     "blurb": "Worked examples, fluency drills, GRE-style questions, and an exit ticket for each topic."
    },
    {
     "name": "Targeted practice",
     "blurb": "A formula sheet, 12 GRE-style questions with answer checking, and step-by-step solutions for one skill area at a time."
    },
    {
     "name": "Writing",
     "blurb": "What separates each Issue essay score, with a prompt bank and model essays."
    },
    {
     "name": "Full-length practice",
     "blurb": "A timed 54-question test covering Quantitative and Verbal Reasoning."
    }
   ]
  },
  {
   "key": "econ",
   "name": "Economics",
   "area": "econ",
   "blurb": "Principles, intermediate micro, public economics, and econometrics.",
   "tag": "Econ",
   "steps": [
    {
     "name": "Reference sheets",
     "blurb": "Every graph from micro and macro in one place, the four market structures side by side, derivative rules and partial derivatives taught step by step, and a translation sheet that turns economics questions into calculus. Keep these open while you work."
    },
    {
     "name": "Principles of economics",
     "blurb": "Taxes, externalities, costs, competition, monopoly, labor, and consumer choice, then GDP, inflation, saving, and money. Each sheet has flashcards and a drill."
    },
    {
     "name": "Micro 1: consumer theory",
     "blurb": "Intermediate micro in course order: the math it leans on, preferences and the budget, the consumer's optimum, demand, elasticity, and income and substitution effects."
    },
    {
     "name": "Micro 2: firms, games & equilibrium",
     "blurb": "Cost curves and profit maximization, game theory, and general equilibrium in exchange and production economies."
    },
    {
     "name": "Public economics",
     "blurb": "Public goods and local finance: decentralization, tax capitalization, and welfare loss."
    },
    {
     "name": "Econometrics",
     "blurb": "OLS theory with an interactive regression line, plus two cheat sheets of key results."
    }
   ]
  },
  {
   "key": "physics",
   "name": "Physics",
   "area": "science",
   "blurb": "Interactive labs for fields and circuits.",
   "tag": "Phys",
   "steps": [
    {
     "name": "Electricity & magnetism",
     "blurb": "Point charges on a live field visualizer, then circuits you build by dragging batteries and bulbs onto a board."
    }
   ]
  },
  {
   "key": "chemistry",
   "name": "Chemistry",
   "area": "science",
   "blurb": "The mole, isotopes, electron configuration and the periodic trends.",
   "tag": "Chem",
   "steps": [
    {
     "name": "Moles and isotopes",
     "blurb": "What a mole is, abundance and average atomic mass, molar mass, and the conversions between atoms, moles and grams."
    },
    {
     "name": "Electrons and periodic trends",
     "blurb": "Shells and the snake through the periodic table, orbital boxes and magnetism, quantum numbers, and why the trends point the way they do."
    }
   ]
  },
  {
   "key": "biology",
   "name": "Biology",
   "area": "science",
   "blurb": "The chemistry of life and beyond.",
   "tag": "Bio",
   "steps": [
    {
     "name": "Foundations",
     "blurb": "The chemistry of life: atoms, bonds, and water, with an atom builder, flashcards, and a self-quiz."
    }
   ]
  },
  {
   "key": "medicine",
   "name": "Medicine",
   "area": "science",
   "blurb": "Graduate-level study sheets for clinical topics.",
   "tag": "Med",
   "steps": [
    {
     "name": "Hematology",
     "blurb": "The five inherited thrombophilias: mechanisms, assay pitfalls, and the 2023 ASH testing recommendations."
    }
   ]
  },
  {
   "key": "psychology",
   "name": "Psychology",
   "area": "science",
   "blurb": "Research methods and study sheets.",
   "tag": "Psy",
   "steps": [
    {
     "name": "Research methods",
     "blurb": "Observational research: types, ethics, sampling, recording, and the classic studies."
    }
   ]
  }
 ],
 "resources": [
  {
   "id": "algebra--factoring-worksheet",
   "path": "algebra/factoring-worksheet.html",
   "title": "Factoring",
   "description": "Work through GCF, grouping, trinomials, squares and cubes with a cheat sheet, challenge problems, and timed practice that checks your answers.",
   "subject": "algebra",
   "topic": "Foundations",
   "order": 1,
   "levels": [
    "Foundations",
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "factoring",
    "gcf",
    "grouping",
    "trinomials",
    "difference of squares",
    "sum of cubes"
   ],
   "content": "theory+practice",
   "builds_on": []
  },
  {
   "id": "algebra--algebra-review-solving-systems-and-quadratics",
   "path": "algebra/algebra-review-solving-systems-and-quadratics.html",
   "title": "Algebra Review: Solving Systems & Quadratics",
   "description": "Review 2x2 and 3x3 systems and quadratic forms, then explore parabolas with sliders and solve fitting and word problems.",
   "subject": "algebra",
   "topic": "Foundations",
   "order": 2,
   "levels": [
    "Foundations",
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "systems of equations",
    "3x3 systems",
    "quadratics",
    "parabolas",
    "word problems",
    "algebra review"
   ],
   "content": "theory+practice",
   "builds_on": [
    "algebra--factoring-worksheet"
   ]
  },
  {
   "id": "algebra--parent-functions-transformations-worksheet",
   "path": "algebra/parent_functions_transformations_worksheet.html",
   "title": "Parent Functions & Transformations",
   "description": "Name the parent, learn where every number goes (horizontal inside, vertical outside), describe and graph step by step, then flashcards, a transformation drill and 25 practice problems.",
   "subject": "algebra",
   "topic": "Functions",
   "order": 3,
   "levels": [
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "parent functions",
    "transformations",
    "function graphs",
    "shifts and stretches",
    "key points"
   ],
   "featured": 2,
   "content": "theory+practice",
   "builds_on": [
    "algebra--algebra-review-solving-systems-and-quadratics"
   ]
  },
  {
   "id": "algebra--polynomials-rational-functions-worksheet",
   "path": "algebra/polynomials_rational_functions_worksheet.html",
   "title": "Polynomials & Rational Functions",
   "description": "Retired on 2026-12-25 and replaced by newer sheets. This address now holds a short forwarding page that links to Asymptotes & Discontinuities, SAT Math 10: Polynomials and Factoring, and ACT Math: Functions and Graphs; the original sheet is kept in retired-sheets/.",
   "subject": "algebra",
   "hidden": true,
   "topic": "Functions",
   "order": 4,
   "levels": [
    "High School"
   ],
   "format": "Study sheet",
   "tags": [
    "polynomials",
    "rational functions",
    "asymptotes",
    "end behavior",
    "degree"
   ],
   "content": "theory+practice",
   "builds_on": [
    "algebra--factoring-worksheet",
    "algebra--parent-functions-transformations-worksheet"
   ]
  },
  {
   "id": "algebra--walkthrough-proof-rational-roots-theorem",
   "path": "algebra/walkthrough-proof-rational-roots-theorem.html",
   "title": "Rational Root Theorem: Proof Walkthrough",
   "description": "Step through a proof of the Rational Root Theorem, moving from key definitions and build-up examples to a concrete case and the general proof.",
   "subject": "algebra",
   "topic": "Proofs",
   "order": 5,
   "levels": [
    "High School",
    "Advanced High School"
   ],
   "format": "Walkthrough",
   "tags": [
    "rational root theorem",
    "proof",
    "polynomial roots",
    "factors",
    "integer coefficients"
   ],
   "content": "theory",
   "builds_on": [
    "algebra--factoring-worksheet"
   ]
  },
  {
   "id": "geometry--triangle-centers",
   "path": "geometry/triangle_centers.html",
   "title": "Triangle Centers",
   "description": "Drag the vertices of a triangle to see how the centroid, incenter, circumcenter and orthocenter are built and where they move.",
   "subject": "geometry",
   "topic": "Triangles",
   "order": 1,
   "levels": [
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "centroid",
    "incenter",
    "circumcenter",
    "orthocenter",
    "triangle geometry",
    "medians"
   ],
   "content": "theory",
   "builds_on": []
  },
  {
   "id": "precalc--exponential-logarithmic-worksheet",
   "path": "precalc/exponential-logarithmic-worksheet.html",
   "title": "Exponential & Logarithmic Functions",
   "description": "Use interactive visualizers to explore exponential and logarithmic functions, then solve equations, apply growth formulas, and practice with checked problems.",
   "subject": "precalc",
   "topic": "Functions & their graphs",
   "order": 1,
   "levels": [
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "exponential functions",
    "logarithms",
    "solving equations",
    "growth and decay",
    "log properties"
   ],
   "content": "theory+practice",
   "builds_on": [
    "algebra--parent-functions-transformations-worksheet"
   ]
  },
  {
   "id": "precalc--asymptotes-discontinuities-worksheet",
   "path": "precalc/asymptotes-discontinuities-worksheet.html",
   "title": "Asymptotes & Discontinuities",
   "description": "Find holes, vertical, horizontal and slant asymptotes of rational functions using a cheat sheet, guided sections, practice problems, and a timed sprint.",
   "subject": "precalc",
   "topic": "Functions & their graphs",
   "order": 2,
   "levels": [
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "asymptotes",
    "holes",
    "rational functions",
    "end behavior",
    "slant asymptotes",
    "discontinuities"
   ],
   "content": "theory+practice",
   "builds_on": [
    "algebra--factoring-worksheet",
    "algebra--parent-functions-transformations-worksheet"
   ]
  },
  {
   "id": "precalc--conic-sections-worksheet",
   "path": "precalc/conic_sections_worksheet.html",
   "title": "Conic Sections",
   "description": "Explore circles, parabolas, ellipses and hyperbolas with a 3D cone slicer, sliders, classification practice, polar form, and applications.",
   "subject": "precalc",
   "topic": "Analytic geometry",
   "order": 3,
   "levels": [
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "conic sections",
    "ellipse",
    "hyperbola",
    "parabola",
    "circle",
    "polar form"
   ],
   "content": "theory+practice",
   "builds_on": [
    "algebra--algebra-review-solving-systems-and-quadratics"
   ]
  },
  {
   "id": "precalc--polar-and-parametric-equations",
   "path": "precalc/polar_and_parametric_equations.html",
   "title": "Polar Graphs & Parametric Equations",
   "description": "Graph polar and parametric curves with a gallery and visualizer, practice converting coordinates, solve applied models, and try AP-style challenge problems.",
   "subject": "precalc",
   "topic": "Analytic geometry",
   "order": 4,
   "levels": [
    "High School",
    "Advanced High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "polar graphs",
    "parametric equations",
    "coordinate conversion",
    "rose curves",
    "applied models"
   ],
   "content": "theory+practice",
   "builds_on": []
  },
  {
   "id": "precalc--sequences-series-worksheet",
   "path": "precalc/sequences_series_worksheet.html",
   "title": "Sequences & Series",
   "description": "Visualize sequences, learn arithmetic and geometric formulas, practice sigma notation and telescoping sums, and see series applied in real situations.",
   "subject": "precalc",
   "topic": "Sequences",
   "order": 5,
   "levels": [
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "arithmetic sequences",
    "geometric sequences",
    "sigma notation",
    "telescoping series",
    "series formulas"
   ],
   "content": "theory+practice",
   "builds_on": []
  },
  {
   "id": "calculus--average-and-instantaneous-rate-of-change",
   "path": "calculus/average-and-instantaneous-rate-of-change.html",
   "title": "Average & Instantaneous Rate of Change",
   "description": "Drag h toward zero to watch a secant line become a tangent, then work examples and two practice rounds with new numbers.",
   "subject": "calculus",
   "topic": "Limits & derivatives",
   "order": 1,
   "levels": [
    "Advanced High School",
    "College"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "rate of change",
    "secant line",
    "tangent line",
    "difference quotient",
    "limits"
   ],
   "content": "theory+practice",
   "builds_on": [
    "algebra--parent-functions-transformations-worksheet"
   ]
  },
  {
   "id": "calculus--derivative-definition-continuity-differentiability-study-sheet",
   "path": "calculus/derivative-definition-continuity-differentiability-study-sheet.html",
   "title": "The Derivative: Definition, Continuity & Differentiability",
   "description": "Review the limit definition of the derivative, continuity, differentiability and the IVT with a cheat sheet, worked problems, flashcards, and timed practice.",
   "subject": "calculus",
   "topic": "Limits & derivatives",
   "order": 2,
   "levels": [
    "Advanced High School",
    "College"
   ],
   "format": "Study sheet",
   "tags": [
    "derivative definition",
    "continuity",
    "differentiability",
    "intermediate value theorem",
    "limits"
   ],
   "content": "theory+practice",
   "builds_on": [
    "calculus--average-and-instantaneous-rate-of-change"
   ]
  },
  {
   "id": "calculus--power-rule-study-sheet",
   "path": "calculus/power-rule-study-sheet.html",
   "title": "Power Rule Study Sheet: Derivative Shortcuts",
   "description": "Learn the power rule, rewrite roots and fractions before differentiating, and find tangent and normal lines using worked problems, flashcards, and timed practice.",
   "subject": "calculus",
   "topic": "Limits & derivatives",
   "order": 3,
   "levels": [
    "Advanced High School",
    "College"
   ],
   "format": "Study sheet",
   "tags": [
    "power rule",
    "derivatives",
    "tangent lines",
    "normal lines",
    "rewriting expressions"
   ],
   "content": "theory+practice",
   "builds_on": [
    "calculus--derivative-definition-continuity-differentiability-study-sheet"
   ]
  },
  {
   "id": "calculus--differentiation-part-1",
   "path": "calculus/differentiation-part-1.html",
   "title": "Derivatives Part 1: Rules & Toolkit",
   "description": "Build a derivative toolkit by reviewing foundations, then learning and practicing the power, product, quotient and chain rules with interactive graphs.",
   "subject": "calculus",
   "topic": "Limits & derivatives",
   "order": 4,
   "levels": [
    "Advanced High School",
    "College"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "power rule",
    "product rule",
    "quotient rule",
    "chain rule",
    "derivative rules"
   ],
   "content": "theory+practice",
   "builds_on": [
    "calculus--power-rule-study-sheet"
   ]
  },
  {
   "id": "calculus--product-and-quotient-rule-practice",
   "path": "calculus/product-and-quotient-rule-practice.html",
   "title": "Product & Quotient Rule Practice",
   "description": "Drill the product and quotient rules and then tangent lines in 18 problems with new numbers, with flashcards and a timer.",
   "subject": "calculus",
   "topic": "Limits & derivatives",
   "order": 5,
   "levels": [
    "Advanced High School",
    "College"
   ],
   "format": "Practice set",
   "tags": [
    "product rule",
    "quotient rule",
    "tangent lines",
    "derivatives",
    "practice problems"
   ],
   "difficulty": "Core",
   "content": "practice",
   "builds_on": [
    "calculus--differentiation-part-1"
   ]
  },
  {
   "id": "calculus--differentiation-rules-study-sheet",
   "path": "calculus/differentiation-rules-study-sheet.html",
   "title": "Differentiation Rules: Power, Product, Quotient & Trig",
   "description": "Review the power, product, quotient and trig rules with proofs, table and graph problems, tangent lines, flashcards, a timed sprint and two mock tests.",
   "subject": "calculus",
   "topic": "Limits & derivatives",
   "order": 6,
   "levels": [
    "Advanced High School",
    "College"
   ],
   "format": "Study sheet",
   "tags": [
    "product rule",
    "quotient rule",
    "trig derivatives",
    "tangent lines",
    "derivative rules",
    "AP Calculus"
   ],
   "content": "theory+practice",
   "builds_on": [
    "calculus--differentiation-part-1"
   ]
  },
  {
   "id": "calculus--chain-rule-practice",
   "path": "calculus/chain-rule-practice.html",
   "title": "Chain Rule Practice: From u to One Line",
   "description": "Move from writing u on each chain rule problem to writing the answer in one line: three stages (write u, box the inside, one line), a step-through that shows where each line of u-work goes, a practice set for each stage, a one-line self-check, mixed practice with full solutions, and a bonus tab on how backpropagation in machine learning is the chain rule.",
   "subject": "calculus",
   "topic": "Limits & derivatives",
   "order": 6.5,
   "levels": [
    "Advanced High School",
    "College"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "chain rule",
    "derivative rules",
    "composite functions",
    "practice problems",
    "backpropagation"
   ],
   "difficulty": "Core",
   "content": "theory+practice",
   "builds_on": [
    "calculus--differentiation-part-1"
   ]
  },
  {
   "id": "calculus--differentiation-part-2",
   "path": "calculus/differentiation-part-2.html",
   "title": "Derivatives Part 2: Chain Rule & Beyond",
   "description": "Practice nested chain rule, implicit and inverse function derivatives, log differentiation, related rates, and linear approximation with interactive graphs and mixed problems.",
   "subject": "calculus",
   "topic": "Limits & derivatives",
   "order": 7,
   "levels": [
    "Advanced High School",
    "College"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "chain rule",
    "implicit differentiation",
    "inverse functions",
    "log differentiation",
    "related rates",
    "linear approximation"
   ],
   "content": "theory+practice",
   "builds_on": [
    "calculus--differentiation-part-1",
    "calculus--product-and-quotient-rule-practice"
   ]
  },
  {
   "id": "calculus--implicit-differentiation-study-sheet",
   "path": "calculus/implicit-differentiation-study-sheet.html",
   "title": "Implicit Differentiation Study Sheet",
   "description": "Learn implicit differentiation as the chain rule on a hidden function, with a four-step method, tangent and normal lines, horizontal and vertical tangents, second derivatives, interactive curve explorers, a term-by-term drill, and two quizzes.",
   "subject": "calculus",
   "topic": "Limits & derivatives",
   "order": 8,
   "levels": [
    "Advanced High School",
    "College"
   ],
   "format": "Study sheet",
   "tags": [
    "implicit differentiation",
    "chain rule",
    "tangent lines",
    "second derivative",
    "product rule",
    "AP Calculus"
   ],
   "content": "theory+practice",
   "builds_on": [
    "calculus--differentiation-part-2",
    "calculus--differentiation-rules-study-sheet"
   ]
  },
  {
   "id": "calculus--derivatives-of-inverse-functions-study-sheet",
   "path": "calculus/derivatives-of-inverse-functions-study-sheet.html",
   "title": "Derivatives of Inverse Functions Study Sheet",
   "description": "Learn the derivative of an inverse function through speed and pace on one run, with a four-step method, matching points from formulas, tables and graphs, tangent lines to the inverse, interactive graphs, try-it problems with worked solutions, a matching point drill, two quizzes, and a challenge tab that derives the inverse trig derivative rules.",
   "subject": "calculus",
   "topic": "Limits & derivatives",
   "order": 8.5,
   "levels": [
    "Advanced High School",
    "College"
   ],
   "format": "Study sheet",
   "tags": [
    "inverse functions",
    "derivative of an inverse",
    "inverse trig derivatives",
    "tangent lines",
    "chain rule",
    "AP Calculus"
   ],
   "content": "theory+practice",
   "builds_on": [
    "calculus--chain-rule-practice",
    "calculus--implicit-differentiation-study-sheet"
   ]
  },
  {
   "id": "calculus--position-velocity-acceleration-graphs-study-sheet",
   "path": "calculus/position-velocity-acceleration-graphs-study-sheet.html",
   "title": "Position, Velocity & Acceleration Graphs Study Sheet",
   "description": "Read position vs. time and velocity vs. time graphs. Drag a time slider to link height, slope and direction, then practice reversals, speed, and speeding up or slowing down with try-it problems, auto-checked graph practice, and two quizzes.",
   "subject": "calculus",
   "topic": "Applications of derivatives",
   "order": 8.9,
   "levels": [
    "Advanced High School",
    "College"
   ],
   "format": "Study sheet",
   "tags": [
    "position vs time graph",
    "velocity vs time graph",
    "motion graphs",
    "acceleration",
    "speeding up and slowing down",
    "ap calculus"
   ],
   "content": "theory+practice",
   "builds_on": [
    "calculus--average-and-instantaneous-rate-of-change",
    "calculus--derivative-definition-continuity-differentiability-study-sheet"
   ]
  },
  {
   "id": "calculus--related-rates-study-sheet",
   "path": "calculus/related-rates-study-sheet.html",
   "title": "Related Rates Study Sheet",
   "description": "Learn a step-by-step process for related rates, with a geometry toolbox, sign and snapshot practice, worked examples, try-it problems with worked solutions, a setup drill, and two quizzes.",
   "subject": "calculus",
   "topic": "Applications of derivatives",
   "order": 9,
   "levels": [
    "Advanced High School",
    "College"
   ],
   "format": "Study sheet",
   "tags": [
    "related rates",
    "implicit differentiation",
    "geometry formulas",
    "rates of change",
    "ap calculus"
   ],
   "content": "theory+practice",
   "builds_on": [
    "calculus--differentiation-part-2",
    "calculus--implicit-differentiation-study-sheet"
   ]
  },
  {
   "id": "calculus--ivt-mvt-rolles-theorem-study-sheet",
   "path": "calculus/ivt-mvt-rolles-theorem-study-sheet.html",
   "title": "IVT, MVT & Rolle's Theorem Study Sheet",
   "description": "Learn the Intermediate Value Theorem, the Mean Value Theorem and Rolle's Theorem through one drive to a friend's house, with interactive graphs, justification sentence frames, worked problems, a which-theorem drill, and two quizzes.",
   "subject": "calculus",
   "topic": "Applications of derivatives",
   "order": 10,
   "levels": [
    "Advanced High School",
    "College"
   ],
   "format": "Study sheet",
   "tags": [
    "intermediate value theorem",
    "mean value theorem",
    "rolle's theorem",
    "extreme value theorem",
    "existence theorems",
    "ap justification"
   ],
   "content": "theory+practice",
   "builds_on": [
    "calculus--derivative-definition-continuity-differentiability-study-sheet"
   ]
  },
  {
   "id": "calculus--ivt-evt-mvt-extrema-sheet",
   "path": "calculus/IVT_EVT_MVT_Extrema_Sheet.html",
   "title": "IVT, EVT, MVT & Extrema: Existence Theorems",
   "description": "Retired on 2026-11-18 and replaced by the IVT, MVT & Rolle's Theorem Study Sheet. This address now holds a short forwarding page that links to it and to the two extrema sheets; the original sheet is kept in retired-sheets/.",
   "subject": "calculus",
   "hidden": true,
   "topic": "Applications of derivatives",
   "order": 10,
   "levels": [
    "Advanced High School"
   ],
   "format": "Cheat sheet",
   "tags": [
    "intermediate value theorem",
    "extreme value theorem",
    "mean value theorem",
    "extrema",
    "ap justification"
   ],
   "content": "reference",
   "builds_on": [
    "calculus--derivative-definition-continuity-differentiability-study-sheet"
   ]
  },
  {
   "id": "calculus--practice-extrema-mvt-worksheet",
   "path": "calculus/practice-extrema-mvt-worksheet.html",
   "title": "Extrema & the Mean Value Theorem: Practice",
   "description": "Practice absolute and local extrema and the Mean Value Theorem using a one-page cheat sheet, a concept sprint, and problem sets.",
   "subject": "calculus",
   "topic": "Applications of derivatives",
   "order": 11,
   "levels": [
    "Advanced High School"
   ],
   "format": "Practice set",
   "tags": [
    "absolute extrema",
    "local extrema",
    "mean value theorem",
    "critical points",
    "ap calculus ab"
   ],
   "content": "practice",
   "builds_on": [
    "calculus--ivt-mvt-rolles-theorem-study-sheet"
   ]
  },
  {
   "id": "calculus--derivative-tests-study-sheet",
   "path": "calculus/Derivative Tests Study Sheet.html",
   "title": "Derivative Tests & Justification Study Sheet",
   "description": "Use first and second derivative tests to find extrema and concavity, read graphs of f prime, analyze particle motion, and practice writing justifications.",
   "subject": "calculus",
   "topic": "Applications of derivatives",
   "order": 12,
   "levels": [
    "Advanced High School",
    "College"
   ],
   "format": "Study sheet",
   "tags": [
    "first derivative test",
    "second derivative test",
    "concavity",
    "inflection points",
    "particle motion",
    "justification"
   ],
   "content": "theory+practice",
   "builds_on": [
    "calculus--practice-extrema-mvt-worksheet"
   ]
  },
  {
   "id": "calculus--applications-of-differentiation",
   "path": "calculus/applications_of_differentiation.html",
   "title": "Applications of Differentiation",
   "description": "Explore extrema, the Mean Value Theorem, curve shape, sketching, and optimization with interactive visualizers, a reference tab, and practice problems.",
   "subject": "calculus",
   "topic": "Applications of derivatives",
   "order": 13,
   "levels": [
    "Advanced High School",
    "College"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "extrema",
    "mean value theorem",
    "curve sketching",
    "optimization",
    "concavity"
   ],
   "content": "theory+practice",
   "builds_on": [
    "calculus--derivative-tests-study-sheet",
    "calculus--related-rates-study-sheet"
   ]
  },
  {
   "id": "calculus--integration-methods-and-practice",
   "path": "calculus/integration_methods_and_practice.html",
   "title": "Integration: Methods & Practice",
   "description": "Approximate area under a curve, review theory, and learn integration techniques with practice sets organized by AB, BC, and advanced levels.",
   "subject": "calculus",
   "topic": "Integration",
   "order": 14,
   "levels": [
    "Advanced High School",
    "College"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "integration techniques",
    "riemann sums",
    "area under a curve",
    "integration by parts",
    "u-substitution",
    "ap calculus bc"
   ],
   "content": "theory+practice",
   "builds_on": [
    "calculus--differentiation-part-2"
   ]
  },
  {
   "id": "calculus--disk-washer-method-practice",
   "path": "calculus/disk-washer-method-practice.html",
   "title": "Disk vs Washer Method Organizer",
   "description": "Compare the disk and washer methods for volumes of revolution with a decision flow, common traps, and practice problems.",
   "subject": "calculus",
   "topic": "Integration",
   "order": 15,
   "levels": [
    "Advanced High School",
    "College"
   ],
   "format": "Organizer",
   "tags": [
    "disk method",
    "washer method",
    "volume of revolution",
    "solids of revolution",
    "integration"
   ],
   "content": "reference",
   "builds_on": [
    "calculus--integration-methods-and-practice"
   ]
  },
  {
   "id": "calculus--moments-physics-and-probability",
   "path": "calculus/moments-physics-and-probability.html",
   "title": "Moments, Center of Mass & Expected Value",
   "description": "See how center of mass and expected value share one idea, with interactive rods, laminas, 3D solids, and second moments to practice.",
   "subject": "calculus",
   "topic": "Integration",
   "order": 16,
   "levels": [
    "College",
    "Advanced College"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "center of mass",
    "expected value",
    "moments",
    "weighted averages",
    "lamina",
    "moment of inertia"
   ],
   "content": "theory+practice",
   "builds_on": [
    "calculus--integration-methods-and-practice"
   ]
  },
  {
   "id": "calculus--numerical-integration-convergence-with-taylor-series",
   "path": "calculus/numerical-integration-convergence-with-taylor-series.html",
   "title": "Midpoint Rule Convergence: Taylor Proof",
   "description": "Follow a Taylor series proof of midpoint rule convergence, with a visualizer and comparisons to left, right and trapezoidal sums.",
   "subject": "calculus",
   "topic": "Integration",
   "order": 17,
   "levels": [
    "College",
    "Advanced College"
   ],
   "format": "Walkthrough",
   "tags": [
    "midpoint rule",
    "numerical integration",
    "taylor series",
    "error bounds",
    "trapezoidal rule"
   ],
   "content": "theory",
   "builds_on": [
    "calculus--integration-methods-and-practice",
    "precalc--sequences-series-worksheet"
   ]
  },
  {
   "id": "calculus--series-convergence-tests-worksheet",
   "path": "calculus/series-convergence-tests-worksheet.html",
   "title": "Series Convergence Tests",
   "description": "Decide whether an infinite series converges with a decision tree: nth-term test, geometric and p-series, ratio and root tests, direct and limit comparison, integral test, and the alternating series test, with absolute versus conditional convergence. Interactive decision tree walker and flowchart, partial sums and ratio explorers, try-it problems with step-by-step solutions on every study tab, quick recall, eighteen worked ratio-test exercises, and a mixed choose-the-test set.",
   "subject": "calculus",
   "topic": "Series",
   "order": 18,
   "levels": [
    "Advanced High School",
    "College"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "infinite series",
    "convergence tests",
    "ratio test",
    "root test",
    "comparison test",
    "limit comparison test",
    "integral test",
    "alternating series test",
    "p-series",
    "geometric series",
    "ap calculus bc"
   ],
   "content": "theory+practice",
   "builds_on": [
    "precalc--sequences-series-worksheet",
    "calculus--integration-methods-and-practice"
   ]
  },
  {
   "id": "calculus--maclaurin-series-worksheet",
   "path": "calculus/maclaurin-series-worksheet.html",
   "title": "Maclaurin and Taylor Series",
   "description": "Derive the Maclaurin coefficient formula, learn the six essential series, operate on power series term by term, find radius and interval of convergence with the ratio test, and bound approximation error with the alternating series and Lagrange bounds. Interactive builders and explorers, try-it problems with step-by-step solutions on every study tab, flashcards, quick recall, two problem sets, and a set of AP-style free-response problems.",
   "subject": "calculus",
   "topic": "Series",
   "order": 19,
   "levels": [
    "Advanced High School",
    "College"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "maclaurin series",
    "taylor series",
    "power series",
    "polynomial approximation",
    "interval of convergence",
    "radius of convergence",
    "lagrange error bound",
    "alternating series error bound",
    "error estimation",
    "euler's formula",
    "ap calculus bc"
   ],
   "content": "theory+practice",
   "builds_on": [
    "calculus--differentiation-rules-study-sheet",
    "calculus--series-convergence-tests-worksheet",
    "precalc--sequences-series-worksheet"
   ]
  },
  {
   "id": "calculus--directional-derivative-worksheet",
   "path": "calculus/directional_derivative_worksheet.html",
   "title": "Gradient & Directional Derivatives",
   "description": "Learn the gradient, directional derivatives, and constrained optimization from core formulas, with interactive graphs, drag activities, and practice problems.",
   "subject": "calculus",
   "topic": "Multivariable",
   "order": 20,
   "levels": [
    "College"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "gradient",
    "directional derivative",
    "partial derivatives",
    "constrained optimization",
    "multivariable calculus"
   ],
   "content": "theory+practice",
   "builds_on": [
    "calculus--differentiation-part-2"
   ]
  },
  {
   "id": "calculus--lagrange-multiplier-worksheet",
   "path": "calculus/lagrange_multiplier_worksheet.html",
   "title": "Lagrange Multipliers: Complete Guide",
   "description": "Learn constrained optimization with theory and geometry, a step-by-step algorithm, solved problems, Desmos graphs, and cases where the method fails.",
   "subject": "calculus",
   "topic": "Multivariable",
   "order": 21,
   "levels": [
    "College"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "lagrange multipliers",
    "constrained optimization",
    "gradient",
    "level curves",
    "multivariable calculus"
   ],
   "content": "theory+practice",
   "builds_on": [
    "calculus--directional-derivative-worksheet",
    "calculus--applications-of-differentiation"
   ]
  },
  {
   "id": "calculus--double-integrals",
   "path": "calculus/double_integrals.html",
   "title": "Double Integrals: Theory & Visualization",
   "description": "Understand double integrals through visuals, theory, and integration techniques, then practice problems including the Gaussian integral.",
   "subject": "calculus",
   "topic": "Multivariable",
   "order": 22,
   "levels": [
    "College"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "double integrals",
    "iterated integrals",
    "volume",
    "gaussian integral",
    "multivariable calculus"
   ],
   "content": "theory+practice",
   "builds_on": [
    "calculus--integration-methods-and-practice",
    "calculus--directional-derivative-worksheet"
   ]
  },
  {
   "id": "calculus--line-integral-worksheet",
   "path": "calculus/line_integral_worksheet.html",
   "title": "Line Integrals: Three Types",
   "description": "Work through line integrals with respect to arc length, coordinates, and vector fields, with practice for each type and a unifying summary.",
   "subject": "calculus",
   "topic": "Multivariable",
   "order": 23,
   "levels": [
    "College"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "line integrals",
    "arc length",
    "vector fields",
    "work",
    "parametrization",
    "calculus iii"
   ],
   "content": "theory+practice",
   "builds_on": [
    "calculus--double-integrals"
   ]
  },
  {
   "id": "calculus--projection-to-gradient-descent-conceptual-map",
   "path": "calculus/projection-to-gradient-descent-conceptual-map.html",
   "title": "From Projection to Gradient Descent",
   "description": "Follow a step-by-step chain from scalar components and directional derivatives to surface normals and the gradient descent algorithm used in machine learning.",
   "subject": "calculus",
   "topic": "Multivariable",
   "order": 24,
   "levels": [
    "College",
    "Advanced College"
   ],
   "format": "Walkthrough",
   "tags": [
    "gradient descent",
    "projection",
    "directional derivative",
    "surface normals",
    "optimization",
    "machine learning"
   ],
   "content": "theory",
   "builds_on": [
    "calculus--directional-derivative-worksheet"
   ]
  },
  {
   "id": "stats--variance-standard-deviation-standard-error-organizer",
   "path": "stats/variance-standard-deviation-standard-error-organizer.html",
   "title": "Variance, SD, SE + Covariance & Correlation",
   "description": "Compare variance, standard deviation, standard error, covariance and correlation side by side in a cheat sheet organizer with practice questions.",
   "subject": "stats",
   "topic": "Descriptive statistics",
   "order": 1,
   "levels": [
    "College"
   ],
   "format": "Organizer",
   "tags": [
    "variance",
    "standard deviation",
    "standard error",
    "covariance",
    "correlation"
   ],
   "content": "reference",
   "builds_on": []
  },
  {
   "id": "number-theory--number-theory-1-modular-arithmetic",
   "path": "number-theory/Number-Theory-1-Modular-Arithmetic.html",
   "title": "Number Theory 1: Modular Arithmetic",
   "description": "Congruence, the division algorithm and negative remainders, residue classes, and the rules for adding and multiplying congruences, each proved step by step, with five interactive widgets, ten worked examples, flashcards, a remainder drill, a proof builder and two quizzes.",
   "subject": "number-theory",
   "topic": "Foundations",
   "order": 1,
   "levels": [
    "Advanced College",
    "Graduate"
   ],
   "format": "Study sheet",
   "tags": [
    "modular arithmetic",
    "congruence",
    "division algorithm",
    "remainders",
    "residue classes",
    "equivalence relations",
    "clock arithmetic",
    "proof by induction",
    "number theory"
   ],
   "content": "theory+practice",
   "builds_on": []
  },
  {
   "id": "number-theory--number-theory-2-gcd-and-the-euclidean-algorithm",
   "path": "number-theory/Number-Theory-2-GCD-and-the-Euclidean-Algorithm.html",
   "title": "Number Theory 2: GCD and the Euclidean Algorithm",
   "description": "The greatest common divisor by listing divisors, by prime factorization and by the Euclidean algorithm, with proofs that the algorithm stops and returns the GCD, a comparison of how each method scales as the numbers grow, four interactive widgets, ten worked examples, flashcards, a GCD drill, a proof builder and two quizzes.",
   "subject": "number-theory",
   "topic": "Foundations",
   "order": 2,
   "levels": [
    "Advanced College",
    "Graduate"
   ],
   "format": "Study sheet",
   "tags": [
    "greatest common divisor",
    "gcd",
    "Euclidean algorithm",
    "coprime",
    "relatively prime",
    "prime factorization",
    "least common multiple",
    "trial division",
    "Lame's theorem",
    "proof by induction",
    "number theory"
   ],
   "content": "theory+practice",
   "builds_on": [
    "number-theory--number-theory-1-modular-arithmetic"
   ]
  },
  {
   "id": "number-theory--number-theory-3-bezouts-identity-and-the-extended-euclidean-algorithm",
   "path": "number-theory/Number-Theory-3-Bezouts-Identity-and-the-Extended-Euclidean-Algorithm.html",
   "title": "Number Theory 3: Bézout's Identity and the Extended Euclidean Algorithm",
   "description": "Linear combinations and Bézout's identity, proved by induction (base case, inductive step, conclusion) and again with the well-ordering principle, the extended Euclidean algorithm by back-substitution and by table, the test for when ax + by = c has integer solutions and the formula for all of them, Euclid's lemma and unique factorization, with four interactive widgets, ten worked examples, flashcards, a Bézout drill, a proof builder and two quizzes.",
   "subject": "number-theory",
   "topic": "Foundations",
   "order": 3,
   "levels": [
    "Advanced College",
    "Graduate"
   ],
   "format": "Study sheet",
   "tags": [
    "Bezout's identity",
    "Bézout",
    "extended Euclidean algorithm",
    "linear combination",
    "Bezout coefficients",
    "linear Diophantine equation",
    "Euclid's lemma",
    "fundamental theorem of arithmetic",
    "unique factorization",
    "well-ordering principle",
    "coprime",
    "proof by induction",
    "number theory"
   ],
   "content": "theory+practice",
   "builds_on": [
    "number-theory--number-theory-2-gcd-and-the-euclidean-algorithm"
   ]
  },
  {
   "id": "number-theory--number-theory-4-primes-and-unique-factorization",
   "path": "number-theory/Number-Theory-4-Primes-and-Unique-Factorization.html",
   "title": "Number Theory 4: Primes and Unique Factorization",
   "description": "Primes and composites, the square-root test and the sieve of Eratosthenes, Euclid's proof that there are infinitely many primes, Euclid's lemma, and the fundamental theorem of arithmetic proved in full (existence by strong induction, uniqueness by matching and cancelling), then what the exponents give you: the divisor test, the number of divisors, the GCD and LCM, and a proof that the square root of 2 is irrational, with five interactive widgets, ten worked examples, flashcards, a primes drill, a proof builder and two quizzes.",
   "subject": "number-theory",
   "topic": "Foundations",
   "order": 4,
   "levels": [
    "Advanced College",
    "Graduate"
   ],
   "format": "Study sheet",
   "tags": [
    "prime numbers",
    "primes",
    "composite numbers",
    "sieve of Eratosthenes",
    "trial division",
    "Euclid's theorem",
    "infinitely many primes",
    "Euclid's lemma",
    "fundamental theorem of arithmetic",
    "unique factorization",
    "prime factorization",
    "strong induction",
    "number of divisors",
    "GCD and LCM",
    "square root of 2 is irrational",
    "prime number theorem",
    "number theory"
   ],
   "content": "theory+practice",
   "builds_on": [
    "number-theory--number-theory-3-bezouts-identity-and-the-extended-euclidean-algorithm"
   ]
  },
  {
   "id": "number-theory--number-theory-5-modular-inverses-and-prime-moduli",
   "path": "number-theory/Number-Theory-5-Modular-Inverses-and-Prime-Moduli.html",
   "title": "Number Theory 5: Modular Inverses and Prime Moduli",
   "description": "Division modulo n: which classes have an inverse (exactly those coprime to the modulus, by Bézout's identity), the extended Euclidean algorithm as the way to find one, when a factor can be cancelled from a congruence, linear congruences ax ≡ b (mod n) with their g solutions or none, units and zero divisors, why every nonzero class is a unit exactly when the modulus is prime (the integers modulo p form a field), the two square roots of 1 modulo a prime, and Wilson's theorem, each proved step by step, with four interactive widgets, ten worked examples, flashcards, an inverses drill, a proof builder and two quizzes.",
   "subject": "number-theory",
   "topic": "Foundations",
   "order": 5,
   "levels": [
    "Advanced College",
    "Graduate"
   ],
   "format": "Study sheet",
   "tags": [
    "modular inverse",
    "multiplicative inverse",
    "units modulo n",
    "zero divisors",
    "linear congruences",
    "cancellation in congruences",
    "extended Euclidean algorithm",
    "prime modulus",
    "field",
    "integers modulo p",
    "square roots of 1",
    "Wilson's theorem",
    "affine cipher",
    "number theory"
   ],
   "content": "theory+practice",
   "builds_on": [
    "number-theory--number-theory-4-primes-and-unique-factorization"
   ]
  },
  {
   "id": "number-theory--number-theory-6-eulers-totient-function",
   "path": "number-theory/Number-Theory-6-Eulers-Totient-Function.html",
   "title": "Number Theory 6: Euler's Totient Function",
   "description": "Counting the units modulo n: the definition of φ(n), the test that a number is coprime to n exactly when no prime factor of n divides it, the formulas φ(p) = p − 1, φ(p^k) = p^k − p^(k−1) and φ(pq) = (p − 1)(q − 1) proved by counting, the product formula and the rule φ(mn) = φ(m)φ(n) for coprime parts (stated here, proved in Sheet 8), why φ(n) is even for n ≥ 3, sorting 1 to n by the GCD with n, Gauss's sum of φ(d) over the divisors of n, and why knowing n and φ(n) reveals the two primes behind an RSA modulus, with five interactive widgets, ten worked examples, flashcards, a totient drill, a proof builder and two quizzes.",
   "subject": "number-theory",
   "topic": "Foundations",
   "order": 6,
   "levels": [
    "Advanced College",
    "Graduate"
   ],
   "format": "Study sheet",
   "tags": [
    "Euler's totient function",
    "phi function",
    "totient",
    "units modulo n",
    "coprime",
    "relatively prime",
    "prime powers",
    "product of two primes",
    "multiplicative function",
    "product formula",
    "inclusion-exclusion",
    "Gauss's sum",
    "fractions in lowest terms",
    "RSA",
    "number theory"
   ],
   "content": "theory+practice",
   "builds_on": [
    "number-theory--number-theory-5-modular-inverses-and-prime-moduli"
   ]
  },
  {
   "id": "number-theory--number-theory-7-fermats-little-theorem-and-eulers-theorem",
   "path": "number-theory/Number-Theory-7-Fermats-Little-Theorem-and-Eulers-Theorem.html",
   "title": "Number Theory 7: Fermat's Little Theorem and Euler's Theorem",
   "description": "What the count φ(n) does: multiplying the units modulo n by a unit rearranges them, which proves Fermat's little theorem a^(p−1) ≡ 1 (mod p) and Euler's theorem a^φ(n) ≡ 1 (mod n); a^p ≡ a for every integer, the inverse as the power a^(p−2), reducing an exponent modulo φ(n), the order of a unit (it divides every exponent that gives 1, so it divides φ(n), and the powers repeat with that period), square and multiply for large powers with its count of multiplications, the Fermat test with pseudoprimes and the Carmichael number 561, and a toy RSA round trip, with five interactive widgets, ten worked examples, flashcards, a powers drill, a proof builder and two quizzes.",
   "subject": "number-theory",
   "topic": "Foundations",
   "order": 7,
   "levels": [
    "Advanced College",
    "Graduate"
   ],
   "format": "Study sheet",
   "tags": [
    "Fermat's little theorem",
    "Euler's theorem",
    "multiplicative order",
    "order of a unit",
    "primitive root",
    "modular exponentiation",
    "square and multiply",
    "fast exponentiation",
    "binary exponentiation",
    "Fermat primality test",
    "pseudoprime",
    "Carmichael number",
    "last digits of powers",
    "RSA",
    "number theory"
   ],
   "content": "theory+practice",
   "builds_on": [
    "number-theory--number-theory-6-eulers-totient-function"
   ]
  },
  {
   "id": "number-theory--number-theory-8-the-chinese-remainder-theorem",
   "path": "number-theory/Number-Theory-8-The-Chinese-Remainder-Theorem.html",
   "title": "Number Theory 8: The Chinese Remainder Theorem",
   "description": "One number described by its remainders: two congruences with coprime moduli m and n have one solution modulo mn (the Chinese remainder theorem), found by substitution or by a formula with two inverses; three or more pairwise coprime moduli, two moduli with a shared factor (a solution when the remainders agree modulo the GCD, and then one class modulo the LCM), the proof that φ(mn) = φ(m)φ(n) for coprime m and n and the product formula for φ(n) that Sheet 6 stated, and uses: a large power one prime-power modulus at a time, and the faster RSA decryption, with four interactive widgets, ten worked examples, flashcards, a remainders drill, a proof builder and two quizzes.",
   "subject": "number-theory",
   "topic": "Foundations",
   "order": 8,
   "levels": [
    "Advanced College",
    "Graduate"
   ],
   "format": "Study sheet",
   "tags": [
    "Chinese remainder theorem",
    "CRT",
    "simultaneous congruences",
    "system of congruences",
    "coprime moduli",
    "pairwise coprime",
    "least common multiple",
    "Euler's totient function",
    "multiplicative function",
    "product formula for the totient",
    "modular exponentiation",
    "last digits of powers",
    "RSA",
    "RSA with CRT",
    "Sunzi",
    "number theory"
   ],
   "content": "theory+practice",
   "builds_on": [
    "number-theory--number-theory-7-fermats-little-theorem-and-eulers-theorem"
   ]
  },
  {
   "id": "number-theory--number-theory-9-rsa",
   "path": "number-theory/Number-Theory-9-RSA.html",
   "title": "Number Theory 9: RSA",
   "description": "The RSA cryptosystem, built from the tools of Sheets 1 to 8: a key from two primes (the modulus n, φ(n), a public exponent e, and the private exponent d found with the extended Euclidean algorithm), encrypting and decrypting with square and multiply, the proof that decryption returns every message (Euler's theorem for messages coprime to n, then one prime at a time with Fermat's little theorem and the Chinese remainder theorem), decrypting one prime at a time, and what keeps a key safe: why factoring matters, how one GCD breaks two keys that share a prime, and why the bare formula is used with padding, with four interactive widgets, ten worked examples, flashcards, an RSA drill, a proof builder and two quizzes.",
   "subject": "number-theory",
   "topic": "Foundations",
   "order": 9,
   "levels": [
    "Advanced College",
    "Graduate"
   ],
   "format": "Study sheet",
   "tags": [
    "RSA",
    "public-key cryptography",
    "public key",
    "private key",
    "public exponent",
    "private exponent",
    "modular exponentiation",
    "square and multiply",
    "extended Euclidean algorithm",
    "modular inverse",
    "Euler's theorem",
    "Fermat's little theorem",
    "Chinese remainder theorem",
    "RSA with CRT",
    "factoring",
    "shared prime",
    "padding",
    "digital signature",
    "cryptography",
    "number theory"
   ],
   "content": "theory+practice",
   "builds_on": [
    "number-theory--number-theory-8-the-chinese-remainder-theorem"
   ]
  },
  {
   "id": "number-theory--number-theory-10-probability-in-cryptography",
   "path": "number-theory/Number-Theory-10-Probability-in-Cryptography.html",
   "title": "Number Theory 10: Probability in Cryptography",
   "description": "The probability side of cryptography, as the last sheet of the series: probability by counting (the complement rule, the addition rule, the union bound and the product rule for repeated draws), the pigeonhole principle and why every hash function has collisions, the birthday problem with its exact formula and two proved bounds, the square-root rule for the length of a fingerprint, fair bits, what a statistical test can and cannot show, and a proof that three outputs reveal a linear congruential generator. Nine theorems proved step by step, a toy hash function and a toy generator to experiment with, and a look at what a generator for cryptography must offer.",
   "subject": "number-theory",
   "topic": "Foundations",
   "order": 10,
   "levels": [
    "Advanced College",
    "Graduate"
   ],
   "format": "Study sheet",
   "tags": [
    "probability",
    "counting",
    "union bound",
    "complement rule",
    "pigeonhole principle",
    "hash function",
    "collision",
    "birthday problem",
    "birthday attack",
    "square-root rule",
    "SHA-256",
    "random bits",
    "statistical test",
    "pseudorandom generator",
    "linear congruential generator",
    "seed",
    "Blum Blum Shub",
    "shared prime",
    "cryptography",
    "number theory"
   ],
   "content": "theory+practice",
   "builds_on": [
    "number-theory--number-theory-9-rsa"
   ]
  },
  {
   "id": "growth-to-rotation--growth-to-rotation-1-exponential-growth-and-the-number-e",
   "path": "growth-to-rotation/Growth-to-Rotation-1-Exponential-Growth-and-the-Number-e.html",
   "title": "Growth to Rotation 1: Exponential Growth and the Number e",
   "description": "A guided discovery of exponential growth and the number e, in five steps: equal steps in time multiply an amount by equal factors, compounding more and more often approaches a ceiling that defines e, the slope of an exponential curve is a constant times its height, base e is the one base whose slope equals its height (so the slope constant is the natural logarithm), and the rule f' = kf with a starting value has exactly one solution, C e^(kx). Ten interactive figures, question boxes that check your work, seven theorems with step-by-step proofs, worked examples, 44 flashcards with Anki export, a drill, a proof builder, and two quizzes. First of five sheets on the road to Euler's formula.",
   "subject": "growth-to-rotation",
   "topic": "Growth",
   "order": 1,
   "levels": [
    "Advanced High School",
    "College"
   ],
   "format": "Study sheet",
   "tags": [
    "exponential growth",
    "the number e",
    "e",
    "compound interest",
    "continuous compounding",
    "compounding",
    "growth factor",
    "doubling time",
    "limit",
    "derivative of an exponential",
    "natural logarithm",
    "ln",
    "slope",
    "tangent line",
    "differential equation",
    "exponential decay",
    "continuous growth rate",
    "Euler's number",
    "Euler's formula",
    "proof",
    "guided discovery",
    "exponential function"
   ],
   "content": "theory+practice",
   "builds_on": [
    "precalc--exponential-logarithmic-worksheet",
    "calculus--derivative-definition-continuity-differentiability-study-sheet"
   ]
  },
  {
   "id": "growth-to-rotation--growth-to-rotation-2-imaginary-numbers-and-the-geometry-of-multiplication",
   "path": "growth-to-rotation/Growth-to-Rotation-2-Imaginary-Numbers-and-the-Geometry-of-Multiplication.html",
   "title": "Growth to Rotation 2: Imaginary Numbers and the Geometry of Multiplication",
   "description": "A guided discovery of the number i and of what multiplication does to the points of a plane, in five steps: a cubic equation whose real solution is reached only by computing with a number whose square is -1, the powers of i and their cycle of four, complex numbers as points of a plane where adding is a shift, multiplying by i as a quarter turn, and the proof that multiplying complex numbers multiplies their lengths and adds their angles. Eight interactive figures, question boxes that check your work, seven theorems with step-by-step proofs, worked examples, 46 flashcards with Anki export, a drill, a proof builder, and two quizzes. Second of five sheets on the road to Euler's formula.",
   "subject": "growth-to-rotation",
   "topic": "Rotation",
   "order": 2,
   "levels": [
    "Advanced High School",
    "College"
   ],
   "format": "Study sheet",
   "tags": [
    "complex numbers",
    "imaginary numbers",
    "imaginary unit",
    "i",
    "powers of i",
    "complex plane",
    "modulus",
    "conjugate",
    "polar form",
    "argument of a complex number",
    "multiplying complex numbers",
    "rotation",
    "quarter turn",
    "stretch and turn",
    "angle sum formulas",
    "cubic formula",
    "Bombelli",
    "Euler's formula",
    "proof",
    "guided discovery"
   ],
   "content": "theory+practice",
   "builds_on": [
    "growth-to-rotation--growth-to-rotation-1-exponential-growth-and-the-number-e",
    "test-prep--act--act-math-complex-numbers-matrices-and-vectors"
   ]
  },
  {
   "id": "growth-to-rotation--growth-to-rotation-3-discovering-eulers-formula",
   "path": "growth-to-rotation/Growth-to-Rotation-3-Discovering-Eulers-Formula.html",
   "title": "Growth to Rotation 3: Discovering Euler's Formula",
   "description": "A guided discovery of Euler's formula in five steps: radians and the limit of sin θ / θ, the velocity of a point that turns around the unit circle, the rule f' = if followed in small steps, the definition of e^(iθ) and the proof that it equals cos θ + i sin θ, and powers, De Moivre's formula and spirals. Eight interactive figures, question boxes that check your work, eight theorems with step-by-step proofs, worked examples, 51 flashcards with Anki export, a drill, a proof builder, and two quizzes. Third of five sheets in the series From Growth to Rotation.",
   "subject": "growth-to-rotation",
   "topic": "Euler's Formula",
   "order": 3,
   "levels": [
    "Advanced High School",
    "College"
   ],
   "format": "Study sheet",
   "tags": [
    "Euler's formula",
    "Euler's identity",
    "e^(i theta)",
    "complex exponential",
    "radians",
    "unit circle",
    "limit of sin x over x",
    "squeeze theorem",
    "derivative of sine",
    "derivative of cosine",
    "Euler's method",
    "compound interest limit",
    "differential equation",
    "uniqueness of solutions",
    "De Moivre's formula",
    "polar form",
    "double-angle formulas",
    "induction",
    "complex numbers",
    "spiral",
    "power series",
    "proof",
    "guided discovery"
   ],
   "content": "theory+practice",
   "builds_on": [
    "growth-to-rotation--growth-to-rotation-1-exponential-growth-and-the-number-e",
    "growth-to-rotation--growth-to-rotation-2-imaginary-numbers-and-the-geometry-of-multiplication"
   ]
  },
  {
   "id": "physics--electric-fields-interactive",
   "path": "physics/electric_fields_interactive.html",
   "title": "Electric Fields: Interactive Worksheet",
   "description": "Place and adjust point charges on a live field visualizer, then review the formulas and theory and check your understanding with practice questions.",
   "subject": "physics",
   "topic": "Electricity & magnetism",
   "order": 1,
   "levels": [
    "High School",
    "Advanced High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "electric fields",
    "electrostatics",
    "point charges",
    "coulomb's law",
    "physics"
   ],
   "featured": 3,
   "content": "theory+practice",
   "builds_on": []
  },
  {
   "id": "physics--circuits-interactive",
   "path": "physics/circuits-interactive.html",
   "title": "Circuits: Interactive Lab",
   "description": "Drag batteries and bulbs onto a board in series or parallel mode, watch current, voltage, and power change, then practice with problems.",
   "subject": "physics",
   "topic": "Electricity & magnetism",
   "order": 2,
   "levels": [
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "circuits",
    "series and parallel",
    "current",
    "voltage",
    "power",
    "physics"
   ],
   "content": "theory+practice",
   "builds_on": []
  },
  {
   "id": "biology--chemistry-of-life-study-sheet",
   "path": "biology/Chemistry_of_Life_Study_Sheet.html",
   "title": "The Chemistry of Life: Atoms, Bonds & Water",
   "description": "Learn how atoms, bonds, and water underlie biology, with key terms, an atom builder, flashcards, and a self-quiz for review.",
   "subject": "biology",
   "topic": "Foundations",
   "order": 1,
   "levels": [
    "Advanced High School",
    "College"
   ],
   "format": "Study sheet",
   "tags": [
    "atoms",
    "chemical bonds",
    "water",
    "biochemistry",
    "intro biology"
   ],
   "content": "theory+practice",
   "builds_on": []
  },
  {
   "id": "chemistry--chemistry-1-abundance-and-the-mole",
   "path": "chemistry/Chemistry-1-Abundance-and-the-Mole.html",
   "title": "Chemistry 1: Abundance and the Mole",
   "description": "The mole as a counting number, abundance and average atomic mass in three steps, molar mass, and the atoms-moles-grams conversions, with calculators, flashcards, a drill and two quizzes.",
   "subject": "chemistry",
   "topic": "Moles and isotopes",
   "order": 1,
   "levels": [
    "High School"
   ],
   "format": "Study sheet",
   "tags": [
    "mole",
    "avogadro's number",
    "isotopes",
    "abundance",
    "average atomic mass",
    "molar mass",
    "conversions"
   ],
   "content": "theory+practice",
   "builds_on": []
  },
  {
   "id": "chemistry--chemistry-2-periodic-trends-and-electrons",
   "path": "chemistry/Chemistry-2-Periodic-Trends-and-Electrons.html",
   "title": "Chemistry 2: Periodic Trends and Electrons",
   "description": "Shells and the snake through the periodic table, electron configuration, orbital boxes and magnetism, quantum numbers, and why atomic radius, ionization energy and electronegativity trend the way they do, with an interactive table, a Bohr builder, flashcards, a drill and two quizzes.",
   "subject": "chemistry",
   "topic": "Electrons and periodic trends",
   "order": 2,
   "levels": [
    "High School"
   ],
   "format": "Study sheet",
   "tags": [
    "electron configuration",
    "periodic table",
    "quantum numbers",
    "hund's rule",
    "paramagnetic",
    "atomic radius",
    "ionization energy",
    "electronegativity"
   ],
   "content": "theory+practice",
   "builds_on": []
  },
  {
   "id": "econ--econ-graphs-master-cheatsheet",
   "path": "econ/econ-graphs-master-cheatsheet.html",
   "title": "Econ Graphs: Master Cheat Sheet",
   "description": "Graph-by-graph reference for micro and macro, from supply and demand to AD-AS and exchange rates, with shifter tables, sliders, and quiz questions.",
   "subject": "econ",
   "topic": "Reference sheets",
   "order": 1,
   "levels": [
    "Advanced High School",
    "College"
   ],
   "format": "Cheat sheet",
   "tags": [
    "graphs",
    "supply & demand",
    "cost curves",
    "aggregate demand",
    "shifters",
    "reference"
   ],
   "content": "reference",
   "builds_on": []
  },
  {
   "id": "econ--market-structure-organizer",
   "path": "econ/market_structure_organizer.html",
   "title": "Market Structure Organizer",
   "description": "Side-by-side comparison of perfect competition, monopolistic competition, oligopoly, and monopoly by firms, products, entry barriers, and price control, plus market dynamics.",
   "subject": "econ",
   "topic": "Reference sheets",
   "order": 2,
   "levels": [
    "Advanced High School",
    "College"
   ],
   "format": "Organizer",
   "tags": [
    "market structure",
    "perfect competition",
    "monopoly",
    "oligopoly",
    "comparison"
   ],
   "difficulty": "Intro",
   "content": "reference",
   "builds_on": [
    "econ--cost-curves-profit-max-micro"
   ]
  },
  {
   "id": "econ--calculus-for-econ-derivative-rules",
   "path": "econ/calculus-for-econ-derivative-rules.html",
   "title": "Calculus for Econ: Derivative Rules",
   "description": "The derivative rules for economics, taught from the start: the power rule, e and ln, and step-by-step methods for the chain, product, and quotient rules, with worked examples you can step through, a which-rule sorter, and practice with full solutions.",
   "subject": "econ",
   "topic": "Reference sheets",
   "order": 2.25,
   "levels": [
    "Advanced High School",
    "College"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "calculus for economics",
    "derivative rules",
    "chain rule",
    "product rule",
    "quotient rule",
    "marginal cost"
   ],
   "difficulty": "Intro",
   "content": "theory+practice",
   "builds_on": []
  },
  {
   "id": "econ--econ-to-calc-translation-sheet",
   "path": "econ/econ-to-calc-translation-sheet.html",
   "title": "Econ to Calculus Translation Sheet",
   "description": "Match each economics question to the calculus that answers it: profit, revenue, and cost optimization, marginal and average curves, and a step-by-step plan for graphing a cubic, with worked examples, tap-and-drag practice, and solutions you can step through.",
   "subject": "econ",
   "topic": "Reference sheets",
   "order": 2.5,
   "levels": [
    "College"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "calculus for economics",
    "optimization",
    "profit maximization",
    "marginal cost",
    "curve sketching",
    "price discrimination"
   ],
   "difficulty": "Core",
   "content": "theory+practice",
   "builds_on": [
    "calculus--differentiation-part-1"
   ]
  },
  {
   "id": "econ--calculus-for-econ-partial-derivatives",
   "path": "econ/calculus-for-econ-partial-derivatives.html",
   "title": "Calculus for Econ: Partial Derivatives",
   "description": "Partial derivatives for economics, one variable at a time: a four-step method for holding the other variable constant, a nudge tool and a surface picture for the idea, the chain, product, and quotient rules with two variables, second-order partials with full worked sets, marginal products and utilities, and MRS and MRTS on indifference curves and isoquants, with practice and full solutions.",
   "subject": "econ",
   "topic": "Reference sheets",
   "order": 2.75,
   "levels": [
    "College"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "calculus for economics",
    "partial derivatives",
    "second-order partials",
    "marginal product",
    "marginal utility",
    "multivariable",
    "marginal rate of substitution",
    "MRTS",
    "indifference curves",
    "isoquants"
   ],
   "difficulty": "Core",
   "content": "theory+practice",
   "builds_on": [
    "econ--calculus-for-econ-derivative-rules"
   ]
  },
  {
   "id": "econ--calculus-for-econ-constrained-optimization",
   "path": "econ/calculus-for-econ-constrained-optimization.html",
   "title": "Calculus for Econ: Constrained Optimization",
   "description": "Constrained optimization with Lagrange multipliers for economics: a one-page formula sheet that says which formula to use and when, a budget explorer for the idea, the Lagrange method step by step, utility with a budget, output with a cost constraint, cost with an output target, what the multiplier means, and how to draw the graph, with practice and full solutions.",
   "subject": "econ",
   "topic": "Reference sheets",
   "order": 2.85,
   "levels": [
    "College"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "calculus for economics",
    "constrained optimization",
    "Lagrange multipliers",
    "utility maximization",
    "cost minimization",
    "budget constraint",
    "Cobb-Douglas",
    "isoquants",
    "formula sheet"
   ],
   "difficulty": "Core",
   "content": "theory+practice",
   "builds_on": [
    "econ--calculus-for-econ-partial-derivatives"
   ]
  },
  {
   "id": "econ--calculus-for-econ-constrained-optimisation",
   "path": "econ/calculus-for-econ-constrained-optimisation.html",
   "title": "Calculus for Econ: Constrained Optimization (old address)",
   "description": "Renamed on 2026-12-14. This address now holds a short forwarding page to econ/calculus-for-econ-constrained-optimization.html.",
   "subject": "econ",
   "hidden": true,
   "topic": "Reference sheets",
   "order": 2.86,
   "levels": [
    "College"
   ],
   "format": "Interactive worksheet",
   "tags": [],
   "difficulty": "Core",
   "content": "theory+practice"
  },
  {
   "id": "econ--calculus-for-econ-elasticity",
   "path": "econ/calculus-for-econ-elasticity.html",
   "title": "Calculus for Econ: Elasticity",
   "description": "Elasticity for economics from the definition up: a one-page formula sheet that says which formula to use and when, a demand explorer for the idea, point and arc elasticity on a straight line, elasticity of supply, the derivative form for curved demand, constant elasticity, the links to marginal and total revenue, and partial elasticities for income, other prices, labor and capital, with practice and full solutions.",
   "subject": "econ",
   "topic": "Reference sheets",
   "order": 2.9,
   "levels": [
    "College"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "calculus for economics",
    "elasticity",
    "price elasticity of demand",
    "arc elasticity",
    "elasticity of supply",
    "marginal revenue",
    "total revenue",
    "income elasticity",
    "cross-price elasticity",
    "partial elasticities",
    "formula sheet"
   ],
   "difficulty": "Core",
   "content": "theory+practice",
   "builds_on": [
    "econ--calculus-for-econ-partial-derivatives"
   ]
  },
  {
   "id": "econ--principles-of-econ--principles-of-econ-midterm-2-study-sheet",
   "path": "econ/Principles of Econ/Principles of Econ - Midterm 2 Study Sheet.html",
   "title": "Principles of Economics: Taxes, Firms, Labor & Consumer Choice",
   "description": "Cheat sheet, study guide, flashcards, and worked practice covering taxes, externalities, costs, competition, monopoly, labor, and consumer choice, with a numbers drill.",
   "subject": "econ",
   "topic": "Principles of economics",
   "order": 3,
   "levels": [
    "Advanced High School",
    "College"
   ],
   "format": "Study sheet",
   "tags": [
    "taxes",
    "externalities",
    "public goods",
    "monopoly",
    "labor",
    "consumer choice"
   ],
   "content": "theory+practice",
   "builds_on": []
  },
  {
   "id": "econ--principles-of-econ--principles-of-economics-gdp-prices-saving-and-money",
   "path": "econ/Principles of Econ/Principles of Economics - GDP Prices Saving and Money.html",
   "title": "Principles of Economics: GDP, Prices, Saving & Money",
   "description": "Cheat sheet, study guide, flashcards, and worked practice covering data and causality, GDP, the CPI and inflation, productivity and growth, saving and investment, banks and the Fed, and the labor force, with a calculation drill.",
   "subject": "econ",
   "topic": "Principles of economics",
   "order": 3.5,
   "levels": [
    "Advanced High School",
    "College"
   ],
   "format": "Study sheet",
   "tags": [
    "GDP",
    "inflation",
    "CPI",
    "saving & investment",
    "money & banking",
    "macro"
   ],
   "content": "theory+practice",
   "builds_on": [
    "econ--principles-of-econ--principles-of-econ-midterm-2-study-sheet"
   ]
  },
  {
   "id": "econ--micro--micro-module0-math-foundations",
   "path": "econ/micro/Micro_Module0_Math_Foundations.html",
   "title": "Math Foundations for Microeconomics",
   "description": "Review of the math behind micro: derivatives, optimization, partial derivatives, exponents, logs, and systems of equations, with interactive graphs and a mixed practice set.",
   "subject": "econ",
   "topic": "Micro 1: consumer theory",
   "order": 4,
   "levels": [
    "College",
    "Advanced College"
   ],
   "format": "Study sheet",
   "tags": [
    "derivatives",
    "optimization",
    "partial derivatives",
    "logarithms",
    "systems of equations",
    "micro math"
   ],
   "difficulty": "Intro",
   "content": "theory+practice",
   "builds_on": [
    "calculus--differentiation-part-1"
   ]
  },
  {
   "id": "econ--micro--preferences-utility-budget-micro",
   "path": "econ/micro/preferences-utility-budget-micro.html",
   "title": "Preferences, Utility & the Budget",
   "description": "Builds consumer theory from preferences, utility, marginal utility, and MRS through the budget line, using interactive graphs, a function tour, and bonus slope practice.",
   "subject": "econ",
   "topic": "Micro 1: consumer theory",
   "order": 5,
   "levels": [
    "College",
    "Advanced College"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "preferences",
    "utility",
    "MRS",
    "budget line",
    "indifference curves",
    "consumer theory"
   ],
   "difficulty": "Core",
   "content": "theory+practice",
   "builds_on": [
    "econ--micro--micro-module0-math-foundations",
    "econ--principles-of-econ--principles-of-econ-midterm-2-study-sheet"
   ]
  },
  {
   "id": "econ--micro--consumer-optimum-micro",
   "path": "econ/micro/consumer-optimum-micro.html",
   "title": "Solving the Consumer's Problem",
   "description": "Combines preferences and the budget line to find the optimal bundle using the tangency rule, with Cobb-Douglas, quasilinear, substitutes, and complements cases plus practice.",
   "subject": "econ",
   "topic": "Micro 1: consumer theory",
   "order": 6,
   "levels": [
    "College",
    "Advanced College"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "consumer optimum",
    "tangency",
    "Cobb-Douglas",
    "quasilinear",
    "Lagrange",
    "utility maximization"
   ],
   "difficulty": "Core",
   "content": "theory+practice",
   "builds_on": [
    "econ--micro--preferences-utility-budget-micro"
   ]
  },
  {
   "id": "econ--demand-curves-micro",
   "path": "econ/demand-curves-micro.html",
   "title": "From Optimum to Demand",
   "description": "Extends the consumer optimum to a full demand curve by varying price, with interactive graphs for Cobb-Douglas, quasilinear, complements, and substitutes.",
   "subject": "econ",
   "topic": "Micro 1: consumer theory",
   "order": 7,
   "levels": [
    "College",
    "Advanced College"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "demand curves",
    "consumer theory",
    "Cobb-Douglas",
    "quasilinear",
    "complements",
    "substitutes"
   ],
   "difficulty": "Core",
   "content": "theory",
   "builds_on": [
    "econ--micro--consumer-optimum-micro"
   ]
  },
  {
   "id": "econ--elasticity-micro",
   "path": "econ/elasticity-micro.html",
   "title": "Elasticity & Market Demand",
   "description": "Explains elasticity and market demand along a line and with constant elasticity, linking revenue and marginal revenue to income and cross elasticities, with practice.",
   "subject": "econ",
   "topic": "Micro 1: consumer theory",
   "order": 8,
   "levels": [
    "College",
    "Advanced College"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "elasticity",
    "market demand",
    "marginal revenue",
    "income elasticity",
    "cross elasticity",
    "revenue"
   ],
   "difficulty": "Core",
   "content": "theory+practice",
   "builds_on": [
    "econ--demand-curves-micro"
   ]
  },
  {
   "id": "econ--income-substitution-effects-micro",
   "path": "econ/income-substitution-effects-micro.html",
   "title": "Income & Substitution Effects",
   "description": "Splits a price change into substitution and income effects using the Slutsky and Hicks methods, with interactive graphs, comparison, and practice.",
   "subject": "econ",
   "topic": "Micro 1: consumer theory",
   "order": 9,
   "levels": [
    "College",
    "Advanced College"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "income effect",
    "substitution effect",
    "Slutsky",
    "Hicks",
    "Giffen goods",
    "demand"
   ],
   "difficulty": "Core",
   "content": "theory+practice",
   "builds_on": [
    "econ--demand-curves-micro"
   ]
  },
  {
   "id": "econ--micro--giffen-vs-ordinary-goods-micro",
   "path": "econ/micro/giffen-vs-ordinary-goods-micro.html",
   "title": "Normal, Inferior & Giffen Goods",
   "description": "Sorts goods as normal, inferior, or Giffen by separating substitution and income effects, with a lab, a three-step chain, practice, and a classification game.",
   "subject": "econ",
   "topic": "Micro 1: consumer theory",
   "order": 10,
   "levels": [
    "College",
    "Advanced College"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "Giffen goods",
    "inferior goods",
    "normal goods",
    "income effect",
    "substitution effect",
    "classification"
   ],
   "difficulty": "Challenge",
   "content": "theory+practice",
   "builds_on": [
    "econ--income-substitution-effects-micro"
   ]
  },
  {
   "id": "econ--micro--midterm1-review-micro",
   "path": "econ/micro/midterm1-review-micro.html",
   "title": "Advanced Microeconomics: Unit 1 Study Guide",
   "description": "Unit 1 consumer theory and exchange economy review with a formula cheat sheet, flashcards, box match, study guide tabs, practice, and timed quizzes.",
   "subject": "econ",
   "topic": "Micro 1: consumer theory",
   "order": 11,
   "levels": [
    "Advanced College"
   ],
   "format": "Study guide",
   "tags": [
    "consumer theory",
    "utility",
    "budget",
    "exchange economy",
    "formulas",
    "flashcards"
   ],
   "content": "theory+practice",
   "builds_on": [
    "econ--micro--giffen-vs-ordinary-goods-micro",
    "econ--micro--exchange-economy-ge-micro"
   ]
  },
  {
   "id": "econ--cost-curves-profit-max-micro",
   "path": "econ/cost-curves-profit-max-micro.html",
   "title": "Cost Curves, Revenue & Profit Maximization",
   "description": "Walks through production, revenue, cost curves, and profit maximization for a firm, with interactive graphs, practice problems, and a bonus on Nash versus Pareto.",
   "subject": "econ",
   "topic": "Micro 2: firms, games & equilibrium",
   "order": 12,
   "levels": [
    "College"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "cost curves",
    "profit maximization",
    "production",
    "marginal revenue",
    "firm theory",
    "Pareto"
   ],
   "difficulty": "Core",
   "content": "theory+practice",
   "builds_on": [
    "econ--elasticity-micro"
   ]
  },
  {
   "id": "econ--game-theory--game-theory-micro",
   "path": "econ/game-theory/game-theory-micro.html",
   "title": "Game Theory",
   "description": "Introduces strategic behavior with definitions, simultaneous and sequential games, repeated games, mixed strategies, and a Cournot bridge, using interactive tools and practice.",
   "subject": "econ",
   "topic": "Micro 2: firms, games & equilibrium",
   "order": 13,
   "levels": [
    "Advanced College"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "game theory",
    "Nash equilibrium",
    "sequential games",
    "repeated games",
    "mixed strategies",
    "Cournot"
   ],
   "difficulty": "Challenge",
   "featured": 4,
   "content": "theory+practice",
   "builds_on": [
    "econ--cost-curves-profit-max-micro"
   ]
  },
  {
   "id": "econ--micro--exchange-economy-ge-micro",
   "path": "econ/micro/exchange-economy-ge-micro.html",
   "title": "General Equilibrium in an Exchange Economy",
   "description": "Covers general equilibrium in an exchange economy with a sandbox, Edgeworth box, Pareto efficiency, contract curve, offer curves, and competitive equilibrium derivations.",
   "subject": "econ",
   "topic": "Micro 2: firms, games & equilibrium",
   "order": 14,
   "levels": [
    "Advanced College"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "general equilibrium",
    "Edgeworth box",
    "Pareto efficiency",
    "contract curve",
    "offer curves",
    "exchange economy"
   ],
   "difficulty": "Challenge",
   "content": "theory",
   "builds_on": [
    "econ--micro--consumer-optimum-micro"
   ]
  },
  {
   "id": "econ--micro--exchange-economy-blueprints",
   "path": "econ/micro/Exchange Economy Blueprints.html",
   "title": "Exchange Economy Blueprints: Contract Curve, Core, Equilibrium & Taxes",
   "description": "Step-by-step blueprints for two-person exchange economy problems: contract curve, core, competitive equilibrium, and lump-sum taxes for every pairing of Cobb-Douglas, quasilinear, Leontief, and linear preferences, with worked examples, try-it problems, and a drag-and-drop Spot the Plan drill.",
   "subject": "econ",
   "topic": "Micro 2: firms, games & equilibrium",
   "order": 15,
   "levels": [
    "Advanced College"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "Edgeworth box",
    "contract curve",
    "core",
    "competitive equilibrium",
    "lump-sum taxes",
    "exchange economy"
   ],
   "difficulty": "Challenge",
   "content": "theory+practice",
   "builds_on": [
    "econ--micro--exchange-economy-ge-micro"
   ]
  },
  {
   "id": "econ--micro--competitive-equilibrium-with-production-robinson-crusoe",
   "path": "econ/micro/Competitive Equilibrium with Production - Robinson Crusoe.html",
   "title": "Competitive Equilibrium with Production: The Robinson Crusoe Economy",
   "description": "Finds competitive equilibrium with production in the Robinson Crusoe economy, covering the planner, firm and consumer choices, welfare, a sprint, and a mock test.",
   "subject": "econ",
   "topic": "Micro 2: firms, games & equilibrium",
   "order": 16,
   "levels": [
    "Advanced College"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "Robinson Crusoe",
    "general equilibrium",
    "production",
    "welfare",
    "planner problem",
    "competitive equilibrium"
   ],
   "difficulty": "Challenge",
   "content": "theory+practice",
   "builds_on": [
    "econ--micro--exchange-economy-ge-micro",
    "econ--cost-curves-profit-max-micro"
   ]
  },
  {
   "id": "econ--micro--production-economy-blueprints",
   "path": "econ/micro/Production Economy Blueprints.html",
   "title": "Production Economy Blueprints: Robinson Crusoe, PPF & the Production Box",
   "description": "Four step-by-step systems for production economy problems: the one-person Robinson Crusoe economy (Pareto optimum vs competitive equilibrium), the PPF from one input, and the production Edgeworth box with Leontief and linear technologies, with worked examples, whole-number practice sets, and a rapid-fire answer sheet.",
   "subject": "econ",
   "topic": "Micro 2: firms, games & equilibrium",
   "order": 17,
   "levels": [
    "Advanced College"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "Robinson Crusoe",
    "production possibilities frontier",
    "production Edgeworth box",
    "Leontief",
    "returns to scale",
    "competitive equilibrium"
   ],
   "difficulty": "Challenge",
   "content": "theory+practice",
   "builds_on": [
    "econ--micro--competitive-equilibrium-with-production-robinson-crusoe",
    "econ--micro--exchange-economy-blueprints"
   ]
  },
  {
   "id": "econ--micro--choice-under-uncertainty",
   "path": "econ/micro/Choice Under Uncertainty.html",
   "title": "Choice Under Uncertainty: Expected Utility and Risk",
   "description": "Lotteries and compound lotteries, the four von Neumann-Morgenstern axioms, an informal proof of the expected utility theorem, the Allais and Ellsberg paradoxes, risk aversion, certainty equivalents and risk premiums, and a preview of insurance, with live widgets, a computation drill, flashcards, and two quizzes.",
   "subject": "econ",
   "topic": "Micro 2: firms, games & equilibrium",
   "order": 18,
   "levels": [
    "Advanced College"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "expected utility",
    "lotteries",
    "independence axiom",
    "Allais paradox",
    "Ellsberg paradox",
    "risk aversion",
    "certainty equivalent",
    "risk premium",
    "insurance"
   ],
   "difficulty": "Core",
   "content": "theory+practice",
   "builds_on": [
    "econ--micro--preferences-utility-budget-micro"
   ]
  },
  {
   "id": "econ--micro--risk-expected-utility-adverse-selection",
   "path": "econ/micro/Risk Expected Utility and Adverse Selection.html",
   "title": "Risk, Expected Utility & Adverse Selection",
   "description": "The lemons market worked start to finish: a formula cheat sheet, a translation table from problem wording to setup, a five-step solving routine, a setup-recognition sprint, and three scaffolded problem sets on expected value, expected utility, certainty equivalents, minimum-belief bets, and the share of high quality sellers a market needs, with a hint before every solution.",
   "subject": "econ",
   "topic": "Micro 2: firms, games & equilibrium",
   "order": 19,
   "levels": [
    "College",
    "Advanced College"
   ],
   "format": "Practice set",
   "tags": [
    "adverse selection",
    "lemons market",
    "asymmetric information",
    "expected value",
    "expected utility",
    "certainty equivalent",
    "risk premium",
    "risk aversion",
    "reservation price"
   ],
   "difficulty": "Core",
   "content": "practice",
   "builds_on": [
    "econ--micro--choice-under-uncertainty"
   ]
  },
  {
   "id": "econ--environmental-econ--evolution-of-environmental-economics",
   "path": "econ/environmental-econ/Evolution of Environmental Economics.html",
   "title": "The Evolution of Environmental Economics",
   "description": "Compares two readings on how environmental economics developed as a field, with research trends, a timeline, a connections map, quiz questions, and flashcards.",
   "subject": "econ",
   "hidden": true,
   "topic": "Environmental economics",
   "order": 16,
   "levels": [
    "Advanced College"
   ],
   "format": "Study sheet",
   "tags": [
    "environmental economics",
    "research trends",
    "history of the field",
    "readings",
    "flashcards"
   ],
   "content": "theory+practice",
   "builds_on": [
    "econ--principles-of-econ--principles-of-econ-midterm-2-study-sheet"
   ]
  },
  {
   "id": "econ--environmental-econ--comparing-environmental-policies",
   "path": "econ/environmental-econ/Comparing Environmental Policies.html",
   "title": "Comparing Environmental Policies (Fullerton 2001)",
   "description": "Turns the guide questions on Fullerton's policy comparison into a practice quiz with a model figure, area quiz, flashcards, and a table reference.",
   "subject": "econ",
   "hidden": true,
   "topic": "Environmental economics",
   "order": 17,
   "levels": [
    "Advanced College"
   ],
   "format": "Practice set",
   "tags": [
    "environmental policy",
    "policy instruments",
    "taxes vs permits",
    "Fullerton",
    "welfare gains",
    "quiz"
   ],
   "content": "practice",
   "builds_on": [
    "econ--environmental-econ--evolution-of-environmental-economics"
   ]
  },
  {
   "id": "econ--environmental-econ--carbon-taxes-vs-cap-and-trade",
   "path": "econ/environmental-econ/Carbon Taxes vs Cap and Trade.html",
   "title": "Carbon Taxes vs. Cap and Trade",
   "description": "Compares carbon taxes with cap and trade using a model, guide-question quiz, exam-style graph questions, an area quiz, flashcards, and a side-by-side cheat sheet.",
   "subject": "econ",
   "hidden": true,
   "topic": "Environmental economics",
   "order": 18,
   "levels": [
    "Advanced College"
   ],
   "format": "Study sheet",
   "tags": [
    "carbon tax",
    "cap and trade",
    "environmental policy",
    "Coase",
    "policy instruments",
    "flashcards"
   ],
   "content": "theory+practice",
   "builds_on": [
    "econ--environmental-econ--comparing-environmental-policies"
   ]
  },
  {
   "id": "econ--environmental-econ--carbon-tax-salience-and-polluter-lists",
   "path": "econ/environmental-econ/Carbon Tax Salience and Polluter Lists.html",
   "title": "Carbon Tax Salience & Polluter Lists",
   "description": "Studies how carbon tax salience and public polluter lists change behavior, with a salience model, identification notes, results reading, a cheat sheet, and flashcards.",
   "subject": "econ",
   "hidden": true,
   "topic": "Environmental economics",
   "order": 19,
   "levels": [
    "Advanced College"
   ],
   "format": "Study sheet",
   "tags": [
    "carbon tax",
    "salience",
    "polluter lists",
    "identification",
    "environmental policy",
    "flashcards"
   ],
   "difficulty": "Challenge",
   "content": "theory+practice",
   "builds_on": [
    "econ--environmental-econ--carbon-taxes-vs-cap-and-trade"
   ]
  },
  {
   "id": "econ--environmental-econ--voluntary-and-information-based-approaches",
   "path": "econ/environmental-econ/Voluntary and Information-Based Approaches.html",
   "title": "Voluntary & Information-Based Approaches",
   "description": "Covers voluntary and information-based environmental policies such as eco-labels and disclosure programs, with a model, guide-question quizzes, flashcards, and a concept map.",
   "subject": "econ",
   "hidden": true,
   "topic": "Environmental economics",
   "order": 20,
   "levels": [
    "Advanced College"
   ],
   "format": "Study sheet",
   "tags": [
    "voluntary approaches",
    "eco-labels",
    "disclosure",
    "environmental policy",
    "information-based policy",
    "flashcards"
   ],
   "content": "theory+practice",
   "builds_on": [
    "econ--environmental-econ--comparing-environmental-policies"
   ]
  },
  {
   "id": "econ--environmental-econ--monitoring-and-local-conditions",
   "path": "econ/environmental-econ/Monitoring and Local Conditions.html",
   "title": "Monitoring & Local Conditions",
   "description": "Examines how monitoring and local conditions shape regulator behavior through three theories, variables and signs, table reading, results, a cheat sheet, and flashcards.",
   "subject": "econ",
   "hidden": true,
   "topic": "Environmental economics",
   "order": 21,
   "levels": [
    "Advanced College"
   ],
   "format": "Study sheet",
   "tags": [
    "monitoring",
    "enforcement",
    "regulation",
    "regression tables",
    "environmental policy",
    "flashcards"
   ],
   "difficulty": "Challenge",
   "content": "theory+practice",
   "builds_on": [
    "econ--environmental-econ--voluntary-and-information-based-approaches"
   ]
  },
  {
   "id": "econ--environmental-econ--bridging-the-energy-efficiency-gap",
   "path": "econ/environmental-econ/Bridging the Energy Efficiency Gap.html",
   "title": "Bridging the Energy Efficiency Gap",
   "description": "Explains the energy efficiency gap and whether it is real, with a model, quiz questions, a policy matcher, flashcards, and a gap map.",
   "subject": "econ",
   "hidden": true,
   "topic": "Environmental economics",
   "order": 22,
   "levels": [
    "Advanced College"
   ],
   "format": "Study sheet",
   "tags": [
    "energy efficiency gap",
    "behavioral economics",
    "policy design",
    "energy",
    "flashcards"
   ],
   "content": "theory+practice",
   "builds_on": [
    "econ--environmental-econ--comparing-environmental-policies"
   ]
  },
  {
   "id": "econ--environmental-econ--rebound-effect-and-efficiency-standards",
   "path": "econ/environmental-econ/Rebound Effect and Efficiency Standards.html",
   "title": "The Rebound Effect & Efficiency Standards",
   "description": "Explores why per-unit efficiency standards may not cut total energy use, covering the rebound effect with a model, quiz questions, flashcards, and a map.",
   "subject": "econ",
   "hidden": true,
   "topic": "Environmental economics",
   "order": 23,
   "levels": [
    "Advanced College"
   ],
   "format": "Study sheet",
   "tags": [
    "rebound effect",
    "efficiency standards",
    "command and control",
    "energy use",
    "flashcards"
   ],
   "content": "theory+practice",
   "builds_on": [
    "econ--environmental-econ--bridging-the-energy-efficiency-gap"
   ]
  },
  {
   "id": "econ--environmental-econ--econ-4800-exam-study-sheet-environmental-policy",
   "path": "econ/environmental-econ/ECON 4800 Exam Study Sheet - Environmental Policy.html",
   "title": "Environmental Policy: Review Study Sheet",
   "description": "Review of environmental policy with a cheat sheet, flashcards, graph gallery, and study tabs on externalities, Coase, Fullerton's eight policies, and taxes versus permits.",
   "subject": "econ",
   "hidden": true,
   "topic": "Environmental economics",
   "order": 24,
   "levels": [
    "Advanced College"
   ],
   "format": "Study guide",
   "tags": [
    "environmental policy",
    "externalities",
    "Coase theorem",
    "taxes vs permits",
    "graph gallery",
    "flashcards"
   ],
   "content": "theory+practice",
   "builds_on": [
    "econ--environmental-econ--carbon-taxes-vs-cap-and-trade",
    "econ--environmental-econ--voluntary-and-information-based-approaches",
    "econ--environmental-econ--bridging-the-energy-efficiency-gap"
   ]
  },
  {
   "id": "econ--public-econ--public-econ-study-sheet-public-goods-and-local-finance",
   "path": "econ/public-econ/Public Econ Study Sheet - Public Goods and Local Finance.html",
   "title": "Public Goods & Local Finance Study Sheet",
   "description": "Review of public goods and local finance with a formula cheat sheet, flashcards, worked solutions, and tabs on decentralization, tax capitalization, and welfare loss.",
   "subject": "econ",
   "topic": "Public economics",
   "order": 25,
   "levels": [
    "Advanced College"
   ],
   "format": "Study sheet",
   "tags": [
    "public goods",
    "local finance",
    "tax capitalization",
    "welfare loss",
    "decentralization",
    "formulas"
   ],
   "content": "theory+practice",
   "builds_on": [
    "econ--principles-of-econ--principles-of-econ-midterm-2-study-sheet"
   ]
  },
  {
   "id": "econ--econometrics--econometrics-cheat-sheet",
   "path": "econ/econometrics/econometrics_cheat_sheet.html",
   "title": "Econometrics Master Cheat Sheet",
   "description": "Reviews OLS theory with an interactive regression line, slope and intercept sliders showing squared residuals, plus two cheat sheets of key econometrics results.",
   "subject": "econ",
   "topic": "Econometrics",
   "order": 26,
   "levels": [
    "Advanced College"
   ],
   "format": "Cheat sheet",
   "tags": [
    "econometrics",
    "OLS",
    "regression",
    "residuals",
    "cheat sheet"
   ],
   "content": "reference",
   "builds_on": [
    "stats--variance-standard-deviation-standard-error-organizer",
    "calculus--differentiation-part-1"
   ]
  },
  {
   "id": "psychology--observational-research-lecture2-study-sheet",
   "path": "psychology/Observational_Research_Lecture2_Study_Sheet.html",
   "title": "Observational Research: Types, Ethics & Data Quality",
   "description": "Review observational research with a one-page cheat sheet covering types, ethics, sampling, recording, and classic studies, plus practice questions and flashcards.",
   "subject": "psychology",
   "topic": "Research methods",
   "order": 1,
   "levels": [
    "College"
   ],
   "format": "Study sheet",
   "tags": [
    "observational research",
    "research methods",
    "research ethics",
    "sampling",
    "psychology"
   ],
   "content": "theory+practice",
   "builds_on": []
  },
  {
   "id": "machine-learning--stats-for-ml-cheat-sheet",
   "path": "machine-learning/Stats-for-ML-Cheat-Sheet.html",
   "title": "Statistics for ML: Formula Cheat Sheet",
   "description": "Quick reference for the probability, expectation, distribution, maximum likelihood, entropy, and calculus results machine learning students should know, with interactive visuals.",
   "subject": "machine-learning",
   "topic": "Math & stats foundations",
   "order": 1,
   "levels": [
    "College",
    "Advanced College"
   ],
   "format": "Cheat sheet",
   "tags": [
    "probability",
    "expectation & variance",
    "mle",
    "entropy",
    "machine learning",
    "statistics"
   ],
   "content": "reference",
   "builds_on": [
    "stats--variance-standard-deviation-standard-error-organizer"
   ]
  },
  {
   "id": "machine-learning--decision-tree-step-through",
   "path": "machine-learning/Decision_Tree_Step_Through.html",
   "title": "Growing a Decision Tree",
   "description": "Step through how a decision tree picks splits, experiment in a split lab, follow the proof that splits never hurt, and practice.",
   "subject": "machine-learning",
   "topic": "Algorithms, step by step",
   "order": 3,
   "levels": [
    "College",
    "Advanced College"
   ],
   "format": "Step-through",
   "tags": [
    "decision trees",
    "splitting",
    "classification",
    "impurity",
    "machine learning"
   ],
   "content": "theory+practice",
   "builds_on": [
    "machine-learning--stats-for-ml-cheat-sheet"
   ]
  },
  {
   "id": "machine-learning--neural-network-step-through",
   "path": "machine-learning/Neural_Network_Step_Through.html",
   "title": "Inside a Simple Neural Network",
   "description": "Cheat sheet, flashcards, and a four-part walkthrough of a 2-3-1 sigmoid network: step through the forward pass, see what each hidden neuron detects, swap in step activations, then derive backprop with an interactive chain-rule path explorer that lights up any parameter's route to the loss. Practice problems and a 12-question quiz.",
   "subject": "machine-learning",
   "topic": "Algorithms, step by step",
   "order": 4,
   "levels": [
    "College",
    "Advanced College"
   ],
   "format": "Step-through",
   "tags": [
    "neural networks",
    "forward pass",
    "sigmoid",
    "backpropagation",
    "machine learning"
   ],
   "content": "theory+practice",
   "builds_on": [
    "machine-learning--matrix-calculus-linear-algebra-toolkit",
    "calculus--projection-to-gradient-descent-conceptual-map"
   ]
  },
  {
   "id": "machine-learning--neural-networks-ii",
   "path": "machine-learning/Neural_Networks_II.html",
   "title": "Neural Networks II: Matrices, ReLU, Residuals, Convolutions",
   "description": "Follow-up to Inside a Simple Neural Network. The same 2-3-1 network rewritten as matrices with a live batch calculator, the ReLU mask and layer Jacobian, backprop in matrix form stepped through on a real batch with every shape printed, residual blocks and why gradients survive depth, a convolution explorer with Sobel and identity kernels plus output-size and parameter calculators, a drill generator that draws random architectures (shapes, parameter count, backprop lines, find the bug), flashcards and a 12-question quiz.",
   "subject": "machine-learning",
   "topic": "Algorithms, step by step",
   "order": 4.5,
   "levels": [
    "College",
    "Advanced College"
   ],
   "format": "Step-through",
   "tags": [
    "neural networks",
    "backpropagation",
    "relu",
    "residual connections",
    "convolutional networks",
    "matrix calculus",
    "machine learning"
   ],
   "content": "theory+practice",
   "builds_on": [
    "machine-learning--neural-network-step-through",
    "machine-learning--matrix-calculus-linear-algebra-toolkit"
   ]
  },
  {
   "id": "machine-learning--kmeans-image-compression-worksheet",
   "path": "machine-learning/kmeans_image_compression_worksheet.html",
   "title": "K-Means Image Compression",
   "description": "Treat a photo as data, watch k-means cluster its colors live, compress the image, and check your understanding of the theory.",
   "subject": "machine-learning",
   "topic": "Algorithms, step by step",
   "order": 5,
   "levels": [
    "College"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "k-means",
    "clustering",
    "image compression",
    "color space",
    "machine learning"
   ],
   "featured": 5,
   "content": "theory+practice",
   "builds_on": [
    "machine-learning--stats-for-ml-cheat-sheet"
   ]
  },
  {
   "id": "machine-learning--semi-supervised-em-step-through",
   "path": "machine-learning/semi_supervised_em_step_through.html",
   "title": "Semi-Supervised EM & Gaussian Mixtures",
   "description": "Watch the EM algorithm run live on labeled and unlabeled data, compare the objectives, study the theory, and test yourself.",
   "subject": "machine-learning",
   "topic": "Algorithms, step by step",
   "order": 6,
   "levels": [
    "Advanced College"
   ],
   "format": "Step-through",
   "tags": [
    "em algorithm",
    "gaussian mixtures",
    "semi-supervised learning",
    "unlabeled data",
    "machine learning"
   ],
   "content": "theory+practice",
   "builds_on": [
    "machine-learning--stats-for-ml-cheat-sheet",
    "machine-learning--kmeans-image-compression-worksheet"
   ]
  },
  {
   "id": "machine-learning--ml-study-guide",
   "path": "machine-learning/ml_study_guide.html",
   "title": "ML Study Guide",
   "description": "Nine-part review of machine learning math, from linear algebra and matrix calculus to regression, GLMs, bias and variance, trees, EM, kernels, and PCA.",
   "subject": "machine-learning",
   "topic": "Review",
   "order": 7,
   "levels": [
    "College",
    "Advanced College"
   ],
   "format": "Study guide",
   "tags": [
    "linear algebra",
    "regression",
    "glms",
    "bias-variance",
    "pca",
    "machine learning"
   ],
   "content": "theory",
   "builds_on": [
    "machine-learning--matrix-calculus-linear-algebra-toolkit",
    "machine-learning--stats-for-ml-cheat-sheet"
   ]
  },
  {
   "id": "machine-learning--matrix-calculus-linear-algebra-toolkit",
   "path": "machine-learning/matrix-calculus-linear-algebra-toolkit.html",
   "title": "Matrix Calculus & Linear Algebra Toolkit",
   "description": "Gradients, Jacobians and shape bookkeeping from one fixed running example, the left/right law for matrix gradients with a filing-machine and outer-product animation, backprop as the chain rule read outer-to-inner with a peel-one-layer stepper, shape dominoes, norms and the spectral norm with a budget picture and power iteration, and Jacobians with a grid-warp explorer.",
   "subject": "machine-learning",
   "topic": "Math & stats foundations",
   "order": 2,
   "levels": [
    "College",
    "Advanced College"
   ],
   "format": "Study sheet",
   "tags": [
    "matrix calculus",
    "gradients",
    "chain rule",
    "backpropagation",
    "tensor shapes",
    "spectral norm",
    "eigenvectors",
    "jacobian",
    "power iteration",
    "machine learning"
   ],
   "content": "theory+practice",
   "builds_on": [
    "calculus--differentiation-part-2",
    "calculus--directional-derivative-worksheet"
   ]
  },
  {
   "id": "machine-learning--deep-learning-exam-review",
   "path": "machine-learning/deep-learning-exam-review.html",
   "title": "Deep Learning Exam Review",
   "description": "Cheat sheet, flashcards, and worked derivations for a deep learning exam: gradient descent variants, batch norm, L1 and L2, backprop Jacobians, vanishing gradients and residual blocks, CNN shapes and parameter counts, LoRA, reading loss curves, and hand-built networks, plus five full exam problems to reproduce from a blank page (logistic-regression chain rule, weighted-BCE backprop, vectorized backprop bug hunt, vanishing gradients, an interactive loss-plot matcher) and a 25-question quiz.",
   "subject": "machine-learning",
   "topic": "Review",
   "order": 9,
   "levels": [
    "College",
    "Advanced College"
   ],
   "format": "Study sheet",
   "tags": [
    "deep learning",
    "backpropagation",
    "batch normalization",
    "residual connections",
    "convolutional networks",
    "regularization",
    "lora",
    "machine learning"
   ],
   "content": "theory+practice",
   "builds_on": [
    "machine-learning--matrix-calculus-linear-algebra-toolkit",
    "machine-learning--neural-network-step-through",
    "machine-learning--ml-study-guide"
   ]
  },
  {
   "id": "machine-learning--reading-training-curves",
   "path": "machine-learning/reading-training-curves.html",
   "title": "Reading Training Curves",
   "description": "How to diagnose a training run from its loss plot: the anatomy of a curve (elbow, best epoch, test upturn, gap, noise floor), a playground where learning rate, batch size, width, depth, dropout, weight decay and dataset size reshape a stylized curve live with steps-per-epoch readouts, a four-step diagnosis method, a drill that generates random ablations to name, the CS230 nine-plot matching problem, and a bonus derivation of vanishing gradients with the flat curve it produces. Flashcards and a 12-question quiz.",
   "subject": "machine-learning",
   "topic": "Review",
   "order": 8.5,
   "levels": [
    "College",
    "Advanced College"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "deep learning",
    "loss curves",
    "overfitting",
    "learning rate",
    "batch size",
    "regularization",
    "vanishing gradients",
    "machine learning"
   ],
   "content": "theory+practice",
   "builds_on": [
    "machine-learning--neural-network-step-through",
    "machine-learning--deep-learning-exam-review"
   ]
  },
  {
   "id": "medical-study-sheets--hematology--inherited-thrombophilias-ashsap-ch19-study-sheet",
   "path": "medical study sheets/hematology/Inherited_Thrombophilias_ASHSAP_Ch19_Study_Sheet.html",
   "title": "Inherited Thrombophilias: Mechanisms, Assays & Testing",
   "description": "Covers the five inherited thrombophilias, their mechanisms, assay pitfalls, and 2023 ASH testing recommendations, with a cheat sheet, practice questions, and flashcards.",
   "subject": "medicine",
   "topic": "Hematology",
   "order": 1,
   "levels": [
    "Graduate"
   ],
   "format": "Study sheet",
   "tags": [
    "thrombophilia",
    "hematology",
    "factor v leiden",
    "coagulation assays",
    "venous thromboembolism"
   ],
   "content": "theory+practice",
   "builds_on": []
  },
  {
   "id": "test-prep--sat-psat-diagnostic",
   "path": "test-prep/SAT-PSAT-Diagnostic.html",
   "title": "PSAT / SAT Diagnostic",
   "description": "Untimed diagnostic covering SAT Reading & Writing and Math, with a built-in timer and Desmos, to show which skills to review next.",
   "subject": "sat",
   "topic": "Take the diagnostic",
   "order": 0,
   "levels": [
    "High School"
   ],
   "format": "Diagnostic",
   "tags": [
    "SAT",
    "PSAT",
    "diagnostic",
    "reading & writing",
    "math",
    "skills assessment"
   ],
   "exams": [
    "SAT",
    "PSAT"
   ],
   "content": "practice",
   "builds_on": []
  },
  {
   "id": "test-prep--test-day-playbook-sat-psat-act",
   "path": "test-prep/Test-Day-Playbook-SAT-PSAT-ACT.html",
   "title": "Test Day Playbook: SAT, PSAT & ACT",
   "description": "Interactive guide to test-day strategy for the SAT, PSAT, and ACT using the CLEAR method. Pick your test and every number switches to match, with a true or false warm up, timers, flashcards, and Bluebook practice.",
   "subject": "sat",
   "topic": "Know the test",
   "order": 1,
   "levels": [
    "High School"
   ],
   "format": "Playbook",
   "tags": [
    "SAT",
    "PSAT",
    "ACT",
    "test-taking strategy",
    "pacing",
    "test day"
   ],
   "exams": [
    "SAT",
    "PSAT",
    "ACT"
   ],
   "variants": {
    "sat": {
     "suffix": "?test=sat",
     "note": "Opens set to the SAT"
    },
    "act": {
     "suffix": "?test=act",
     "note": "Opens set to the ACT"
    }
   },
   "content": "theory",
   "builds_on": []
  },
  {
   "id": "test-prep--sat--sat-reading-1-student-notes",
   "path": "test-prep/sat/SAT-Reading-1-Student-Notes.html",
   "title": "SAT Reading 1: Student Notes (SCORE)",
   "description": "Teaches the SCORE method for Student Notes questions on SAT Reading & Writing, with a game plan, timed sprint, practice section, and answers.",
   "subject": "sat",
   "topic": "Reading & Writing",
   "group": "Reading",
   "order": 2,
   "levels": [
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "SAT",
    "reading & writing",
    "student notes",
    "SCORE",
    "test strategy"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "theory+practice",
   "builds_on": []
  },
  {
   "id": "test-prep--sat--sat-grammar-1-transitions",
   "path": "test-prep/sat/SAT-Grammar-1-Transitions.html",
   "title": "SAT Grammar 1: Transitions (LINK)",
   "description": "Teaches the LINK method for transition questions on SAT Reading & Writing, with a game plan, practice section, flashcards, and strategy tips.",
   "subject": "sat",
   "topic": "Reading & Writing",
   "group": "Grammar",
   "order": 3,
   "levels": [
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "SAT",
    "grammar",
    "transitions",
    "LINK",
    "reading & writing"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "theory+practice",
   "builds_on": []
  },
  {
   "id": "test-prep--sat--sat-grammar-2-sentence-boundaries",
   "path": "test-prep/sat/SAT-Grammar-2-Sentence-Boundaries.html",
   "title": "SAT Grammar 2: Sentence Boundaries",
   "description": "Teaches how to choose the right punctuation between sentence parts on the SAT, with fragment checks, eliminating twins, three boundary patterns, and practice.",
   "subject": "sat",
   "topic": "Reading & Writing",
   "group": "Grammar",
   "order": 4,
   "levels": [
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "SAT",
    "grammar",
    "sentence boundaries",
    "punctuation",
    "fragments",
    "run-ons"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "theory+practice",
   "builds_on": [
    "test-prep--sat--sat-grammar-1-transitions"
   ]
  },
  {
   "id": "test-prep--sat--sat-grammar-3-commas-1-extra-information",
   "path": "test-prep/sat/SAT-Grammar-3-Commas-1-Extra-Information.html",
   "title": "SAT Grammar 3: Commas 1, Extra Information",
   "description": "Teaches the lift-out test for commas, dashes, and parentheses around extra information on the SAT, with tap-to-lift skill practice, a 20-question practice section, and an exit ticket.",
   "subject": "sat",
   "topic": "Reading & Writing",
   "group": "Grammar",
   "order": 5,
   "levels": [
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "SAT",
    "grammar",
    "commas",
    "punctuation",
    "dashes",
    "parentheses",
    "reading & writing"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "theory+practice",
   "builds_on": [
    "test-prep--sat--sat-grammar-2-sentence-boundaries"
   ]
  },
  {
   "id": "test-prep--sat--sat-grammar-4-commas-2-essential-or-extra",
   "path": "test-prep/sat/SAT-Grammar-4-Commas-2-Essential-or-Extra.html",
   "title": "SAT Grammar 4: Commas 2, Essential or Extra?",
   "description": "Teaches when a name, a title, or a part that starts with that, which or who takes commas on the SAT, and how to punctuate however between two sentences, with quick-choice skill practice, a 20-question practice section, and an exit ticket.",
   "subject": "sat",
   "topic": "Reading & Writing",
   "group": "Grammar",
   "order": 6,
   "levels": [
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "SAT",
    "grammar",
    "commas",
    "punctuation",
    "transitions",
    "names and titles",
    "reading & writing"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "theory+practice",
   "builds_on": [
    "test-prep--sat--sat-grammar-3-commas-1-extra-information"
   ]
  },
  {
   "id": "test-prep--sat--sat-grammar-5-commas-3-every-comma-needs-a-job",
   "path": "test-prep/sat/SAT-Grammar-5-Commas-3-Every-Comma-Needs-a-Job.html",
   "title": "SAT Grammar 5: Commas 3, Every Comma Needs a Job",
   "description": "Teaches the commas in lists, between describing words, and after openers on the SAT, the places where a comma does not belong, and a five-job check that reviews the whole comma series, with find-the-extra-comma skill practice, a 20-question practice section, and an exit ticket.",
   "subject": "sat",
   "topic": "Reading & Writing",
   "group": "Grammar",
   "order": 7,
   "levels": [
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "SAT",
    "grammar",
    "commas",
    "punctuation",
    "lists",
    "unnecessary commas",
    "reading & writing"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "theory+practice",
   "builds_on": [
    "test-prep--sat--sat-grammar-4-commas-2-essential-or-extra"
   ]
  },
  {
   "id": "test-prep--sat--sat-grammar-6-apostrophes",
   "path": "test-prep/sat/SAT-Grammar-6-Apostrophes.html",
   "title": "SAT Grammar 6: Apostrophes",
   "description": "Teaches when a noun takes an apostrophe on the SAT and where the apostrophe goes, using a two-question decision tree: one owner or more than one, then whether the owner word ends in s. Covers plural or possessive, two nouns in a row, and its, their and whose against it's, they're and who's, with walk-the-tree and find-the-extra-apostrophe skill practice, a 20-question practice section, and an exit ticket.",
   "subject": "sat",
   "topic": "Reading & Writing",
   "group": "Grammar",
   "order": 7.25,
   "levels": [
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "SAT",
    "grammar",
    "apostrophes",
    "punctuation",
    "possessive nouns",
    "plural or possessive",
    "its vs it's",
    "their they're there",
    "whose vs who's",
    "decision tree",
    "reading & writing"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "theory+practice",
   "builds_on": [
    "test-prep--sat--sat-grammar-5-commas-3-every-comma-needs-a-job"
   ]
  },
  {
   "id": "test-prep--sat--sat-grammar-7-transitions-and-punctuation-mixed-review",
   "path": "test-prep/sat/SAT-Grammar-7-Transitions-and-Punctuation-Mixed-Review.html",
   "title": "SAT Grammar 7: Transitions and Punctuation, Mixed Review",
   "description": "A cumulative review of SAT Grammar 1 to 6: transitions, sentence boundaries, commas and apostrophes mixed together as they are on the test. Practices reading the answer choices to name the question type, with a one-page table of the main check from each sheet, quick-choice skill practice, a 22-question practice section scored by sheet, and an exit ticket.",
   "subject": "sat",
   "topic": "Reading & Writing",
   "group": "Grammar",
   "order": 7.3,
   "levels": [
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "SAT",
    "grammar",
    "mixed review",
    "cumulative review",
    "transitions",
    "punctuation",
    "sentence boundaries",
    "commas",
    "apostrophes",
    "reading & writing"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "practice",
   "builds_on": [
    "test-prep--sat--sat-grammar-6-apostrophes"
   ]
  },
  {
   "id": "test-prep--sat--sat-grammar-8-verbs-agreement-and-tense",
   "path": "test-prep/sat/SAT-Grammar-8-Verbs-Agreement-and-Tense.html",
   "title": "SAT Grammar 8: Verbs, Agreement and Tense",
   "description": "Teaches SAT verb questions as three checks: does the verb agree with its subject, does it match the time, and is it a real verb. Most of the sheet is subject-verb agreement: finding the subject behind a phrase, a pair of commas or a that piece, and subjects that only look plural. Tense is taught by time clues, with no tense names, and summed up on a timeline. Includes tap-the-subject skill practice, a 20-question practice section, and an exit ticket.",
   "subject": "sat",
   "topic": "Reading & Writing",
   "group": "Grammar",
   "order": 7.35,
   "levels": [
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "SAT",
    "grammar",
    "verbs",
    "subject-verb agreement",
    "verb tense",
    "singular or plural",
    "finding the subject",
    "real verb",
    "reading & writing"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "theory+practice",
   "builds_on": [
    "test-prep--sat--sat-grammar-2-sentence-boundaries",
    "test-prep--sat--sat-grammar-3-commas-1-extra-information"
   ]
  },
  {
   "id": "test-prep--sat--sat-grammar-9-pronouns-agreement-and-clear-reference",
   "path": "test-prep/sat/SAT-Grammar-9-Pronouns-Agreement-and-Clear-Reference.html",
   "title": "SAT Grammar 9: Pronouns, Agreement and Clear Reference",
   "description": "Teaches SAT pronoun questions with one method: read the choices, find the noun the pronoun stands for and count it, then match and put the noun back. Most of the sheet is agreement: finding the noun in the sentence before, past a nearer noun or inside a phrase, and choosing it or they, its or their. Also covers the questions where a pronoun is not clear and the answer names the noun, and has a short section on who, whom and which. Includes tap-the-noun skill practice, a 20-question practice section, and an exit ticket.",
   "subject": "sat",
   "topic": "Reading & Writing",
   "group": "Grammar",
   "order": 7.4,
   "levels": [
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "SAT",
    "grammar",
    "pronouns",
    "pronoun agreement",
    "antecedent",
    "clear reference",
    "its or their",
    "who or whom",
    "reading & writing"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "theory+practice",
   "builds_on": [
    "test-prep--sat--sat-grammar-6-apostrophes",
    "test-prep--sat--sat-grammar-8-verbs-agreement-and-tense"
   ]
  },
  {
   "id": "test-prep--sat--sat-grammar-10-modifiers-parallel-structure-and-comparisons",
   "path": "test-prep/sat/SAT-Grammar-10-Modifiers-Parallel-Structure-and-Comparisons.html",
   "title": "SAT Grammar 10: Modifiers, Parallel Structure and Comparisons",
   "description": "Teaches three SAT sentence-structure topics with one method: find the partner and check that the two match. Modifiers: an opening phrase describes the noun right after the comma, and a describing piece sits next to its noun. Parallel structure: the items in a list or a pair take the same form. Comparisons: compare like with like, using that of and those of. Includes tap-what-it-describes skill practice, a 20-question practice section, and an exit ticket.",
   "subject": "sat",
   "topic": "Reading & Writing",
   "group": "Grammar",
   "order": 7.45,
   "levels": [
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "SAT",
    "grammar",
    "modifiers",
    "dangling modifier",
    "misplaced modifier",
    "parallel structure",
    "comparisons",
    "that of or those of",
    "reading & writing"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "theory+practice",
   "builds_on": [
    "test-prep--sat--sat-grammar-8-verbs-agreement-and-tense",
    "test-prep--sat--sat-grammar-9-pronouns-agreement-and-clear-reference"
   ]
  },
  {
   "id": "test-prep--sat--sat-grammar-11-verbs-pronouns-and-modifiers-mixed-review",
   "path": "test-prep/sat/SAT-Grammar-11-Verbs-Pronouns-and-Modifiers-Mixed-Review.html",
   "title": "SAT Grammar 11: Verbs, Pronouns and Modifiers, Mixed Review",
   "description": "A cumulative review of SAT Grammar 8 to 10: verbs, pronouns, modifiers, parallel structure and comparisons mixed together as they are on the test. Practices reading the answer choices to name the question type, with a one-page table of the main checks from the three sheets, quick-choice skill practice, a 22-question practice section scored by skill, and an exit ticket.",
   "subject": "sat",
   "topic": "Reading & Writing",
   "group": "Grammar",
   "order": 7.47,
   "levels": [
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "SAT",
    "grammar",
    "mixed review",
    "cumulative review",
    "subject-verb agreement",
    "verb tense",
    "pronouns",
    "modifiers",
    "parallel structure",
    "comparisons",
    "reading & writing"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "practice",
   "builds_on": [
    "test-prep--sat--sat-grammar-8-verbs-agreement-and-tense",
    "test-prep--sat--sat-grammar-9-pronouns-agreement-and-clear-reference",
    "test-prep--sat--sat-grammar-10-modifiers-parallel-structure-and-comparisons"
   ]
  },
  {
   "id": "test-prep--sat--sat-words-in-context-strategy",
   "path": "test-prep/sat/SAT-Words-in-Context-Strategy.html",
   "title": "SAT Words in Context: Strategy",
   "description": "Teaches a five-step method for SAT Words in Context questions: cover the choices, find the clue, say your own word, match, and reread. Covers Same, So and Switch clues, choices you do not know, and familiar words with a second meaning, with tap-the-clue and type-your-own-word skill practice, a 20-question practice section, and an exit ticket. Every answer choice is a different word from the 120 study words in the three Words in Context sets.",
   "subject": "sat",
   "topic": "Reading & Writing",
   "group": "Words in Context",
   "order": 7.5,
   "levels": [
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "SAT",
    "vocabulary",
    "words in context",
    "strategy",
    "context clues",
    "reading & writing"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "theory+practice",
   "builds_on": []
  },
  {
   "id": "test-prep--sat--sat-words-in-context-1-words-1-40",
   "path": "test-prep/sat/SAT-Words-in-Context-1-Words-1-40.html",
   "title": "SAT Words in Context: Set 1 (Words 1–40)",
   "description": "Forty SAT vocabulary words with flashcards you can hide to quiz yourself, strategy tips, and 40 practice questions that test each word in context.",
   "subject": "sat",
   "topic": "Reading & Writing",
   "group": "Words in Context",
   "order": 8,
   "levels": [
    "High School"
   ],
   "format": "Practice set",
   "tags": [
    "SAT",
    "vocabulary",
    "words in context",
    "flashcards",
    "reading & writing"
   ],
   "exams": [
    "SAT"
   ],
   "content": "practice",
   "builds_on": []
  },
  {
   "id": "test-prep--sat--sat-words-in-context-2-words-41-80",
   "path": "test-prep/sat/SAT-Words-in-Context-2-Words-41-80.html",
   "title": "SAT Words in Context: Set 2 (Words 41–80)",
   "description": "Forty more SAT vocabulary words with hideable flashcards for self-quizzing, strategy tips, and 40 practice questions that test each word in context.",
   "subject": "sat",
   "topic": "Reading & Writing",
   "group": "Words in Context",
   "order": 9,
   "levels": [
    "High School"
   ],
   "format": "Practice set",
   "tags": [
    "SAT",
    "vocabulary",
    "words in context",
    "flashcards",
    "reading & writing"
   ],
   "exams": [
    "SAT"
   ],
   "content": "practice",
   "builds_on": [
    "test-prep--sat--sat-words-in-context-1-words-1-40"
   ]
  },
  {
   "id": "test-prep--sat--sat-words-in-context-3-words-81-120",
   "path": "test-prep/sat/SAT-Words-in-Context-3-Words-81-120.html",
   "title": "SAT Words in Context: Set 3 (Words 81–120)",
   "description": "Another forty SAT vocabulary words with hideable flashcards for self-quizzing, strategy tips, and 40 practice questions that test each word in context.",
   "subject": "sat",
   "topic": "Reading & Writing",
   "group": "Words in Context",
   "order": 10,
   "levels": [
    "High School"
   ],
   "format": "Practice set",
   "tags": [
    "SAT",
    "vocabulary",
    "words in context",
    "flashcards",
    "reading & writing"
   ],
   "exams": [
    "SAT"
   ],
   "content": "practice",
   "builds_on": [
    "test-prep--sat--sat-words-in-context-2-words-41-80"
   ]
  },
  {
   "id": "test-prep--sat--sat-reading-2-three-strategies-mixed-review",
   "path": "test-prep/sat/SAT-Reading-2-Three-Strategies-Mixed-Review.html",
   "title": "SAT Reading 2: Three Strategies, Mixed Review",
   "description": "A mixed review of SAT Reading and Writing: 12 short SAT-style texts with one question each, covering words in context, purpose, main idea, evidence, inference, sentence boundaries, commas, transitions, and student notes. The same 12 questions appear on three strategy tabs (Text First, Question First, Check Each Choice). On each question you tap the proof and compare it with the model highlight, and a Compare tab shows which strategy suited you on each question type.",
   "subject": "sat",
   "topic": "Reading & Writing",
   "group": "Reading",
   "order": 10.5,
   "levels": [
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "SAT",
    "mixed review",
    "reading strategies",
    "evidence",
    "grammar",
    "words in context",
    "reading & writing"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "theory+practice",
   "builds_on": [
    "test-prep--sat--sat-reading-1-student-notes",
    "test-prep--sat--sat-grammar-1-transitions",
    "test-prep--sat--sat-grammar-2-sentence-boundaries",
    "test-prep--sat--sat-grammar-3-commas-1-extra-information",
    "test-prep--sat--sat-grammar-4-commas-2-essential-or-extra",
    "test-prep--sat--sat-grammar-5-commas-3-every-comma-needs-a-job",
    "test-prep--sat--sat-words-in-context-strategy"
   ]
  },
  {
   "id": "test-prep--sat--sat-reading-3-main-idea-and-details",
   "path": "test-prep/sat/SAT-Reading-3-Main-Idea-and-Details.html",
   "title": "SAT Reading 3: Main Idea and Details",
   "description": "Teaches SAT Central Ideas and Details questions on short texts: say the main idea in your own words before you read the choices, find the line that answers a detail question, and read stories, poems and older language. Each choice that misses carries a label (too narrow, too broad, not in the text and others) with a one-line reason. Includes tap-the-claim and quick-choice skill practice, a 16-question practice section scored by skill and by type of text, and an exit ticket. The stories and poems are public-domain excerpts.",
   "subject": "sat",
   "topic": "Reading & Writing",
   "group": "Reading",
   "order": 10.6,
   "levels": [
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "SAT",
    "reading",
    "main idea",
    "central ideas and details",
    "details",
    "literary texts",
    "poetry",
    "reading comprehension",
    "reading & writing"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "theory+practice",
   "builds_on": []
  },
  {
   "id": "test-prep--sat--sat-reading-4-text-structure-and-purpose",
   "path": "test-prep/sat/SAT-Reading-4-Text-Structure-and-Purpose.html",
   "title": "SAT Reading 4: Text Structure and Purpose",
   "description": "Teaches SAT Text Structure and Purpose questions on short texts: say what a text does before you read the choices, test the verb of each purpose choice, read the sentences around an underlined part to find its job, and split a text into two moves to describe its structure. Each choice that misses carries a label (half right, different part of the text, not in the text and others) with a one-line reason. Includes skill practice on naming the verb, sentence jobs and finding the shift, a 16-question practice section scored by skill and by type of text, and an exit ticket. The stories and poems are public-domain excerpts.",
   "subject": "sat",
   "topic": "Reading & Writing",
   "group": "Reading",
   "order": 10.65,
   "levels": [
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "SAT",
    "reading",
    "purpose",
    "text structure and purpose",
    "function of a sentence",
    "text structure",
    "literary texts",
    "poetry",
    "reading comprehension",
    "reading & writing"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "theory+practice",
   "builds_on": [
    "test-prep--sat--sat-reading-3-main-idea-and-details"
   ]
  },
  {
   "id": "test-prep--sat--sat-reading-5-textual-evidence",
   "path": "test-prep/sat/SAT-Reading-5-Textual-Evidence.html",
   "title": "SAT Reading 5: Textual Evidence",
   "description": "Teaches SAT Command of Evidence questions that use words alone: find the claim, say what would show it, then test each choice as supports, weakens or neither. Covers findings that support or weaken a hypothesis, claims with more than one part, examples that illustrate a claim, and quotations from stories and poems. Each choice that misses carries a label (on the topic but off the claim, opposite, half of what the question asks and others) with a one-line reason. Includes skill practice on stating the claim, sorting findings and matching every part, a 16-question practice section scored by skill and by type of text, and an exit ticket. The quotations are from public-domain works.",
   "subject": "sat",
   "topic": "Reading & Writing",
   "group": "Reading",
   "order": 10.7,
   "levels": [
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "SAT",
    "reading",
    "command of evidence",
    "textual evidence",
    "support a claim",
    "weaken a claim",
    "quotations",
    "literary texts",
    "poetry",
    "reading comprehension",
    "reading & writing"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "theory+practice",
   "builds_on": [
    "test-prep--sat--sat-reading-4-text-structure-and-purpose"
   ]
  },
  {
   "id": "test-prep--sat--sat-reading-6-quantitative-evidence",
   "path": "test-prep/sat/SAT-Reading-6-Quantitative-Evidence.html",
   "title": "SAT Reading 6: Quantitative Evidence",
   "description": "Teaches SAT Command of Evidence questions that come with a table or a graph: read the labels, find the claim, then check each choice twice, once against the data and once against the claim. Covers tables, bar graphs, line graphs and scatterplots, and choices that are true to the data but miss the claim. Each choice that misses carries a label (read a different row, column or line; missed the scale or the units; on the topic but off the claim; half of what the question asks and others) with a one-line reason. Includes skill practice on reading values and testing statements against data, a 16-question practice section scored by skill and by type of table or graph, and an exit ticket. Six of the tables and graphs use real data; the rest are made up for practice.",
   "subject": "sat",
   "topic": "Reading & Writing",
   "group": "Reading",
   "order": 10.75,
   "levels": [
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "SAT",
    "reading",
    "command of evidence",
    "quantitative evidence",
    "tables",
    "bar graphs",
    "line graphs",
    "scatterplots",
    "data",
    "reading comprehension",
    "reading & writing"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "theory+practice",
   "builds_on": [
    "test-prep--sat--sat-reading-5-textual-evidence"
   ]
  },
  {
   "id": "test-prep--sat--sat-reading-7-inferences",
   "path": "test-prep/sat/SAT-Reading-7-Inferences.html",
   "title": "SAT Reading 7: Inferences",
   "description": "How to answer SAT Reading questions that end with a blank and ask which choice most logically completes the text. The method is Finish It First: list the facts, finish the text in your own words, then keep the choice that the facts make certain. Lessons cover arguments (cause and effect, a turn, ruling out an explanation), study results (what a finding shows, and a conclusion that is not too strong), and if-then claims (only if, requires, and why a link is not a cause). Includes 24 quick Skill Practice items, a 16-question practice section with a reason for every choice, and an exit ticket.",
   "subject": "sat",
   "topic": "Reading & Writing",
   "group": "Reading",
   "order": 10.8,
   "levels": [
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "SAT",
    "reading",
    "inferences",
    "logical completion",
    "if-then reasoning",
    "correlation and causation",
    "reading & writing"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "theory+practice",
   "builds_on": [
    "test-prep--sat--sat-reading-6-quantitative-evidence"
   ]
  },
  {
   "id": "test-prep--sat--sat-reading-8-cross-text-connections",
   "path": "test-prep/sat/SAT-Reading-8-Cross-Text-Connections.html",
   "title": "SAT Reading 8: Cross-Text Connections",
   "description": "How to answer SAT Reading questions that give two short texts on one subject and ask how they connect. The method is One Text at a Time: say what Text 1 claims, say what Text 2 claims, name the link (agrees, disagrees, or agrees in part), then match. Lessons cover how the author of Text 2 would respond to a claim in Text 1, what both authors would accept, and how the two texts relate or differ. Each choice that misses carries a label (the other author's view, opposite, too strong, half right and others) with a one-line reason. Includes 24 quick Skill Practice items, a 16-question practice section scored by skill, and an exit ticket.",
   "subject": "sat",
   "topic": "Reading & Writing",
   "group": "Reading",
   "order": 10.85,
   "levels": [
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "SAT",
    "reading",
    "cross-text connections",
    "paired texts",
    "two texts",
    "author's view",
    "reading comprehension",
    "reading & writing"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "theory+practice",
   "builds_on": [
    "test-prep--sat--sat-reading-7-inferences"
   ]
  },
  {
   "id": "test-prep--sat--sat-reading-9-reading-skills-mixed-review",
   "path": "test-prep/sat/SAT-Reading-9-Reading-Skills-Mixed-Review.html",
   "title": "SAT Reading 9: Reading Skills, Mixed Review",
   "description": "A mixed review of the six kinds of SAT Reading question taught in SAT Reading 3 to 8: main idea and details, structure and purpose, textual evidence, tables and graphs, inferences, and two texts. The new habit is to read the question first and name its kind, since the kind tells you which method to use. Lessons cover the words in a question that name its kind, one text asked two different ways, and a one-line reminder of each method with a link back to its sheet. Each choice that misses carries a label with a one-line reason. Includes 26 quick Skill Practice items, a 22-question practice section scored by kind of question, and a six-question exit ticket.",
   "subject": "sat",
   "topic": "Reading & Writing",
   "group": "Reading",
   "order": 10.9,
   "levels": [
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "SAT",
    "reading",
    "mixed review",
    "question types",
    "main idea",
    "text structure and purpose",
    "command of evidence",
    "inferences",
    "cross-text connections",
    "reading comprehension",
    "reading & writing"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "theory+practice",
   "builds_on": [
    "test-prep--sat--sat-reading-8-cross-text-connections"
   ]
  },
  {
   "id": "test-prep--sat--sat-desmos-strategies",
   "path": "test-prep/sat/SAT-Desmos-Strategies.html",
   "title": "SAT Math: Desmos Strategies",
   "description": "Retired on 2026-11-12 and replaced by the SAT Desmos series (SAT Desmos 1, 2 and 3). This address now holds a short forwarding page that links to the three sheets; the original sheet is kept in retired-sheets/.",
   "subject": "sat",
   "hidden": true,
   "topic": "Math",
   "order": 11,
   "levels": [
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "SAT",
    "math",
    "Desmos",
    "calculator",
    "graphing",
    "answer formatting"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "theory+practice",
   "builds_on": []
  },
  {
   "id": "test-prep--sat--sat-desmos-1-core-moves",
   "path": "test-prep/sat/SAT-Desmos-1-Core-Moves.html",
   "title": "SAT Desmos 1: Core Moves",
   "description": "Teaches nine core Desmos skills for the digital SAT, from typing equations as printed to intersections, sliders, and a line of best fit, with worked examples, skill practice, an SAT-style practice set, challenge questions, Bluebook answer-entry practice, and an exit ticket.",
   "subject": "sat",
   "topic": "Math",
   "group": "Desmos",
   "order": 12,
   "levels": [
    "High School"
   ],
   "format": "Practice set",
   "tags": [
    "SAT",
    "math",
    "Desmos",
    "calculator",
    "graphing",
    "systems of equations",
    "answer formatting"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "featured": 1,
   "content": "theory+practice",
   "builds_on": []
  },
  {
   "id": "test-prep--sat--sat-desmos-2-next-steps",
   "path": "test-prep/sat/SAT-Desmos-2-Next-Steps.html",
   "title": "SAT Desmos 2: Next Steps",
   "description": "Teaches eight further Desmos skills for the digital SAT, built around the tilde: finding unknown constants, reading the RMSE report, bracket systems, identities, the touching condition, circles, statistics lists, and degree mode, with worked examples, skill practice, an SAT-style practice set, challenge questions, and an exit ticket.",
   "subject": "sat",
   "topic": "Math",
   "group": "Desmos",
   "order": 13,
   "levels": [
    "High School"
   ],
   "format": "Practice set",
   "tags": [
    "SAT",
    "math",
    "Desmos",
    "calculator",
    "regression",
    "systems of equations",
    "circles",
    "statistics"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "theory+practice",
   "builds_on": [
    "test-prep--sat--sat-desmos-1-core-moves",
    "test-prep--sat--sat-math-3-functions"
   ]
  },
  {
   "id": "test-prep--sat--sat-desmos-3-mixed-practice",
   "path": "test-prep/sat/SAT-Desmos-3-Mixed-Practice.html",
   "title": "SAT Desmos 3: Mixed Practice",
   "description": "Practice for the 17 Desmos skills from SAT Desmos 1 and 2, with no new teaching: quick skill-practice questions, 38 questions grouped by move with a shuffle option, a 15-question timed SAT-style set with Desmos and algebra solutions, and an exit ticket.",
   "subject": "sat",
   "topic": "Math",
   "group": "Desmos",
   "order": 14,
   "levels": [
    "High School"
   ],
   "format": "Practice set",
   "tags": [
    "SAT",
    "math",
    "Desmos",
    "calculator",
    "mixed practice",
    "timed practice",
    "regression",
    "systems of equations"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "practice",
   "builds_on": [
    "test-prep--sat--sat-desmos-1-core-moves",
    "test-prep--sat--sat-desmos-2-next-steps"
   ]
  },
  {
   "id": "test-prep--sat--sat-math-strategies",
   "path": "test-prep/sat/SAT-Math-Strategies.html",
   "title": "SAT Math Strategies",
   "description": "Teaches four strategies that work across SAT math topics: pick a number, match the pattern in an equation that is true for every x, run a point through an equation to find a parameter, and use the answer choices. Each strategy has three worked examples of different kinds, followed by skill practice, an SAT-style practice set, challenge questions, and an exit ticket.",
   "subject": "sat",
   "topic": "Math",
   "group": "Strategies",
   "order": 14.5,
   "levels": [
    "High School"
   ],
   "format": "Practice set",
   "tags": [
    "SAT",
    "math",
    "strategies",
    "pick a number",
    "plugging in",
    "answer choices",
    "backsolving",
    "parameters",
    "identical equations",
    "constants"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "theory+practice",
   "builds_on": []
  },
  {
   "id": "test-prep--sat--sat-math-1-linear-equations",
   "path": "test-prep/sat/SAT-Math-1-Linear-Equations.html",
   "title": "SAT Math 1: Linear Equations",
   "description": "Reviews slope, intercepts, linear forms, and systems on the SAT, with worked examples, fluency drills, a gauntlet, challenge questions, and an exit ticket.",
   "subject": "sat",
   "topic": "Math",
   "group": "Topic sheets",
   "order": 15,
   "levels": [
    "High School"
   ],
   "format": "Practice set",
   "tags": [
    "SAT",
    "math",
    "linear equations",
    "slope",
    "systems of equations",
    "Desmos"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "practice",
   "builds_on": [
    "test-prep--sat--sat-desmos-1-core-moves"
   ]
  },
  {
   "id": "test-prep--sat--sat-math-systems-of-equations",
   "path": "test-prep/sat/SAT-Math-Systems-of-Equations.html",
   "title": "SAT Math 2: Systems of Equations",
   "description": "Reviews systems of linear equations on the SAT: substitution, elimination, solving for what the question asks, the crossing point on a graph and in Desmos, writing a system from a word problem, one solution, no solution or infinitely many solutions, and finding a constant from the number of solutions or from a known solution, with worked examples, skill practice, an SAT-style practice set, challenge questions, and an exit ticket.",
   "subject": "sat",
   "topic": "Math",
   "group": "Topic sheets",
   "order": 16,
   "levels": [
    "High School"
   ],
   "format": "Practice set",
   "tags": [
    "SAT",
    "math",
    "systems of equations",
    "substitution",
    "elimination",
    "linear word problems",
    "number of solutions",
    "no solution",
    "infinitely many solutions",
    "constants",
    "parameters",
    "Desmos"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "practice",
   "builds_on": [
    "test-prep--sat--sat-math-1-linear-equations",
    "test-prep--sat--sat-desmos-1-core-moves",
    "test-prep--sat--sat-desmos-2-next-steps"
   ]
  },
  {
   "id": "test-prep--sat--sat-math-2-quadratics",
   "path": "test-prep/sat/SAT-Math-2-Quadratics.html",
   "title": "SAT Math 3: Quadratics",
   "description": "Reviews the three forms of a parabola, factoring, the vertex, the discriminant, and line-parabola systems on the SAT, with worked examples, fluency drills, an SAT-style practice set, challenge questions, and an exit ticket.",
   "subject": "sat",
   "topic": "Math",
   "group": "Topic sheets",
   "order": 17,
   "levels": [
    "High School"
   ],
   "format": "Practice set",
   "tags": [
    "SAT",
    "math",
    "quadratics",
    "factoring",
    "discriminant",
    "parabola",
    "vertex",
    "systems of equations",
    "Desmos"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "practice",
   "builds_on": [
    "test-prep--sat--sat-math-1-linear-equations",
    "algebra--factoring-worksheet"
   ]
  },
  {
   "id": "test-prep--sat--sat-math-3-functions",
   "path": "test-prep/sat/SAT-Math-3-Functions.html",
   "title": "SAT Math 4: Functions",
   "description": "Reviews function notation, domain and where a function is undefined, composition, equations true for all values of x, translations, and range on the SAT, with worked examples, fluency drills, an SAT-style practice set, challenge questions, and an exit ticket.",
   "subject": "sat",
   "topic": "Math",
   "group": "Topic sheets",
   "order": 18,
   "levels": [
    "High School"
   ],
   "format": "Practice set",
   "tags": [
    "SAT",
    "math",
    "functions",
    "domain and range",
    "composition of functions",
    "identities",
    "transformations",
    "Desmos"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "practice",
   "builds_on": [
    "test-prep--sat--sat-math-2-quadratics"
   ]
  },
  {
   "id": "test-prep--sat--sat-math-5-ratios-rates-proportions",
   "path": "test-prep/sat/SAT-Math-5-Ratios-Rates-Proportions.html",
   "title": "SAT Math 5: Ratios, Rates and Proportions",
   "description": "Reviews ratios, proportions and unit rates, direct variation, average speed and unit conversion, inverse variation, and combined work on the SAT, with worked examples, skill practice, an SAT-style practice set, challenge questions, and an exit ticket.",
   "subject": "sat",
   "topic": "Math",
   "group": "Topic sheets",
   "order": 19,
   "levels": [
    "High School"
   ],
   "format": "Practice set",
   "tags": [
    "SAT",
    "math",
    "ratios",
    "proportions",
    "unit rates",
    "direct variation",
    "inverse variation",
    "average speed",
    "unit conversion",
    "work rate"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "practice",
   "builds_on": [
    "test-prep--sat--sat-math-1-linear-equations"
   ]
  },
  {
   "id": "test-prep--sat--sat-math-6-percentages",
   "path": "test-prep/sat/SAT-Math-6-Percentages.html",
   "title": "SAT Math 6: Percentages",
   "description": "Reviews percent of a number, percent change, the multiplier, changes in a row, working backward to an original value, percent sentences with letters, and mixtures on the SAT, with worked examples, skill practice, an SAT-style practice set, challenge questions, and an exit ticket.",
   "subject": "sat",
   "topic": "Math",
   "group": "Topic sheets",
   "order": 20,
   "levels": [
    "High School"
   ],
   "format": "Practice set",
   "tags": [
    "SAT",
    "math",
    "percentages",
    "percent change",
    "percent increase and decrease",
    "multiplier",
    "mixtures"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "practice",
   "builds_on": [
    "test-prep--sat--sat-math-5-ratios-rates-proportions"
   ]
  },
  {
   "id": "test-prep--sat--sat-math-7-exponents-and-exponential-models",
   "path": "test-prep/sat/SAT-Math-7-Exponents-and-Exponential-Models.html",
   "title": "SAT Math 7: Exponents and Exponential Models",
   "description": "Reviews the exponent laws, negative and zero exponents, fractional exponents and roots, matching bases, growth and decay factors, reading an exponential model, half-life, doubling time, population growth, compound interest, and finding a constant in a model on the SAT, with worked examples, skill practice, an SAT-style practice set, challenge questions, and an exit ticket.",
   "subject": "sat",
   "topic": "Math",
   "group": "Topic sheets",
   "order": 21,
   "levels": [
    "High School"
   ],
   "format": "Practice set",
   "tags": [
    "SAT",
    "math",
    "exponents",
    "radicals",
    "rational exponents",
    "exponential growth and decay",
    "exponential models",
    "half-life",
    "doubling time",
    "compound interest",
    "population growth",
    "average rate of change",
    "Desmos"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "practice",
   "builds_on": [
    "test-prep--sat--sat-math-6-percentages",
    "test-prep--sat--sat-math-3-functions"
   ]
  },
  {
   "id": "test-prep--sat--sat-math-10-modeling-and-scatterplots",
   "path": "test-prep/sat/SAT-Math-10-Modeling-and-Scatterplots.html",
   "title": "SAT Math 8: Modeling and Scatterplots",
   "description": "Reviews modeling on the SAT: what the slope and the intercept of a linear model mean, writing and solving a linear equation from a word problem, direct and inverse variation, telling a linear model from an exponential one, scatterplots and the line of best fit, the correlation coefficient, and a constant in a model with average rate of change, with worked examples, skill practice, an SAT-style practice set, challenge questions, and an exit ticket.",
   "subject": "sat",
   "topic": "Math",
   "group": "Topic sheets",
   "order": 22,
   "levels": [
    "High School"
   ],
   "format": "Practice set",
   "tags": [
    "SAT",
    "math",
    "modeling",
    "linear models",
    "slope and intercept",
    "word problems",
    "direct variation",
    "inverse variation",
    "exponential models",
    "scatterplots",
    "line of best fit",
    "correlation coefficient",
    "linear regression",
    "average rate of change",
    "Desmos"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "practice",
   "builds_on": [
    "test-prep--sat--sat-math-1-linear-equations",
    "test-prep--sat--sat-math-5-ratios-rates-proportions",
    "test-prep--sat--sat-math-7-exponents-and-exponential-models",
    "test-prep--sat--sat-desmos-1-core-moves"
   ]
  },
  {
   "id": "test-prep--sat--sat-math-11-inequalities-and-absolute-value",
   "path": "test-prep/sat/SAT-Math-11-Inequalities-and-Absolute-Value.html",
   "title": "SAT Math 9: Inequalities and Absolute Value",
   "description": "Reviews inequalities and absolute value on the SAT: solving a linear inequality, writing one from words, graphing an inequality and a system of inequalities in the xy-plane, absolute value equations and inequalities as distances, the greatest or least value in a shaded region, and the combined range of two intervals, with worked examples, skill practice, an SAT-style practice set, challenge questions, and an exit ticket.",
   "subject": "sat",
   "topic": "Math",
   "group": "Topic sheets",
   "order": 23,
   "levels": [
    "High School"
   ],
   "format": "Practice set",
   "tags": [
    "SAT",
    "math",
    "inequalities",
    "linear inequalities",
    "systems of inequalities",
    "absolute value",
    "compound inequalities",
    "number lines",
    "shaded regions",
    "greatest and least values",
    "Desmos"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "practice",
   "builds_on": [
    "test-prep--sat--sat-math-1-linear-equations",
    "test-prep--sat--sat-math-2-quadratics",
    "test-prep--sat--sat-desmos-1-core-moves"
   ]
  },
  {
   "id": "test-prep--sat--sat-math-9-polynomials-and-factoring",
   "path": "test-prep/sat/SAT-Math-9-Polynomials-and-Factoring.html",
   "title": "SAT Math 10: Polynomials and Factoring",
   "description": "Reviews polynomials on the SAT: factoring in order, a pattern inside a bigger expression, identical equations and matching coefficients, the factor theorem, zeros and x-intercepts, and the remainder theorem, with worked examples, skill practice, an SAT-style practice set, challenge questions, and an exit ticket.",
   "subject": "sat",
   "topic": "Math",
   "group": "Topic sheets",
   "order": 24,
   "levels": [
    "High School"
   ],
   "format": "Practice set",
   "tags": [
    "SAT",
    "math",
    "polynomials",
    "factoring",
    "difference of squares",
    "identical equations",
    "matching coefficients",
    "factor theorem",
    "remainder theorem",
    "zeros and x-intercepts",
    "Desmos"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "practice",
   "builds_on": [
    "test-prep--sat--sat-math-2-quadratics",
    "test-prep--sat--sat-math-3-functions"
   ]
  },
  {
   "id": "test-prep--sat--sat-math-16-center-spread-and-data-displays",
   "path": "test-prep/sat/SAT-Math-16-Center-Spread-and-Data-Displays.html",
   "title": "SAT Math 11: Center, Spread and Data Displays",
   "description": "Reviews statistics on the SAT: mean, median and mode, reading dot plots, frequency tables and histograms, how an outlier or a new value moves the mean and the median, range and standard deviation by comparison, box plots, and quartiles from a list, with worked examples, skill practice, an SAT-style practice set, challenge questions, and an exit ticket.",
   "subject": "sat",
   "topic": "Math",
   "group": "Topic sheets",
   "order": 25,
   "levels": [
    "High School"
   ],
   "format": "Practice set",
   "tags": [
    "SAT",
    "math",
    "statistics",
    "mean",
    "median",
    "mode",
    "range",
    "standard deviation",
    "outliers",
    "dot plots",
    "histograms",
    "frequency tables",
    "box plots",
    "interquartile range",
    "Desmos"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "practice",
   "builds_on": [
    "test-prep--sat--sat-math-6-percentages",
    "test-prep--sat--sat-desmos-1-core-moves"
   ]
  },
  {
   "id": "test-prep--sat--sat-math-4-triangles",
   "path": "test-prep/sat/SAT-Math-4-Triangles.html",
   "title": "SAT Math 12: Triangles",
   "description": "Reviews parallel lines and transversals, the angles of a triangle, the Pythagorean theorem, special right triangles, the triangle inequality, triangles that share a height, the altitude to the hypotenuse, and congruent triangles on the SAT, with worked examples, skill practice, an SAT-style practice set, challenge questions, and an exit ticket.",
   "subject": "sat",
   "topic": "Math",
   "group": "Topic sheets",
   "order": 26,
   "levels": [
    "High School"
   ],
   "format": "Practice set",
   "tags": [
    "SAT",
    "math",
    "geometry",
    "triangles",
    "parallel lines",
    "angles",
    "Pythagorean theorem",
    "special right triangles",
    "triangle inequality",
    "congruent triangles"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "practice",
   "builds_on": [
    "test-prep--sat--sat-math-1-linear-equations"
   ]
  },
  {
   "id": "test-prep--sat--sat-math-4b-special-right-triangles",
   "path": "test-prep/sat/SAT-Math-4B-Special-Right-Triangles.html",
   "title": "SAT Math 13: Special Right Triangles",
   "description": "A closer look at the 45-45-90 and 30-60-90 triangles on the SAT: both side patterns from memory, finding x from any given side, and the figures where these triangles appear (squares, circles, equilateral triangles, hexagons), with worked examples, skill practice, an SAT-style practice set, challenge questions, and an exit ticket.",
   "subject": "sat",
   "topic": "Math",
   "group": "Topic sheets",
   "order": 27,
   "levels": [
    "High School"
   ],
   "format": "Practice set",
   "tags": [
    "SAT",
    "math",
    "geometry",
    "triangles",
    "special right triangles",
    "45-45-90",
    "30-60-90",
    "equilateral triangles",
    "squares and circles",
    "regular hexagons"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "practice",
   "builds_on": [
    "test-prep--sat--sat-math-4-triangles"
   ]
  },
  {
   "id": "test-prep--sat--sat-math-8-circle-equations",
   "path": "test-prep/sat/SAT-Math-8-Circle-Equations.html",
   "title": "SAT Math 14: Circle Equations",
   "description": "Reviews circles in the xy-plane on the SAT: standard form, completing the square, area and circumference from the equation, writing the equation from a center or a diameter, circles tangent to an axis, and semicircle symmetry, with worked examples, skill practice, an SAT-style practice set, challenge questions, and an exit ticket.",
   "subject": "sat",
   "topic": "Math",
   "group": "Topic sheets",
   "order": 28,
   "levels": [
    "High School"
   ],
   "format": "Practice set",
   "tags": [
    "SAT",
    "math",
    "geometry",
    "circles",
    "circle equations",
    "completing the square",
    "center and radius",
    "coordinate geometry",
    "Desmos"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "practice",
   "builds_on": [
    "test-prep--sat--sat-math-2-quadratics",
    "test-prep--sat--sat-math-4-triangles"
   ]
  },
  {
   "id": "test-prep--sat--sat-math-8b-arcs-sectors-and-angles",
   "path": "test-prep/sat/SAT-Math-8B-Arcs-Sectors-and-Angles.html",
   "title": "SAT Math 15: Arcs, Sectors and Angles",
   "description": "Reviews circle geometry on the SAT: a short introduction to radians, central angles and arcs, arc length and sector area in both degrees and radians, tangent lines, inscribed angles, and a circle inscribed in a right triangle, with worked examples, skill practice, an SAT-style practice set, challenge questions, and an exit ticket.",
   "subject": "sat",
   "topic": "Math",
   "group": "Topic sheets",
   "order": 29,
   "levels": [
    "High School"
   ],
   "format": "Practice set",
   "tags": [
    "SAT",
    "math",
    "geometry",
    "circles",
    "arc length",
    "sector area",
    "central angles",
    "inscribed angles",
    "tangent lines",
    "radians"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "practice",
   "builds_on": [
    "test-prep--sat--sat-math-8-circle-equations"
   ]
  },
  {
   "id": "test-prep--sat--sat-math-4c-similar-figures",
   "path": "test-prep/sat/SAT-Math-4C-Similar-Figures.html",
   "title": "SAT Math 16: Similar Figures",
   "description": "Reviews similar figures on the SAT: matching sides and the scale factor, similar triangles made by parallel lines, how lengths, areas and volumes scale, and regions between similar figures, with worked examples, skill practice, an SAT-style practice set, challenge questions, and an exit ticket.",
   "subject": "sat",
   "topic": "Math",
   "group": "Topic sheets",
   "order": 30,
   "levels": [
    "High School"
   ],
   "format": "Practice set",
   "tags": [
    "SAT",
    "math",
    "geometry",
    "similar triangles",
    "similar figures",
    "scale factor",
    "area ratios",
    "volume ratios",
    "parallel lines"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "practice",
   "builds_on": [
    "test-prep--sat--sat-math-4-triangles",
    "test-prep--sat--sat-math-5-ratios-rates-proportions"
   ]
  },
  {
   "id": "test-prep--sat--sat-math-13-trigonometry",
   "path": "test-prep/sat/SAT-Math-13-Trigonometry.html",
   "title": "SAT Math 17: Trigonometry",
   "description": "Reviews trigonometry on the SAT: sine, cosine and tangent in a right triangle, finding a side from a ratio, finding an angle with an inverse ratio, complementary angles and sin x = cos(90 - x), ratios in similar triangles, degrees and radians, the identity sin^2 x + cos^2 x = 1, and a short unit circle rule, with worked examples, skill practice, an SAT-style practice set, challenge questions, and an exit ticket.",
   "subject": "sat",
   "topic": "Math",
   "group": "Topic sheets",
   "order": 31,
   "levels": [
    "High School"
   ],
   "format": "Practice set",
   "tags": [
    "SAT",
    "math",
    "trigonometry",
    "sine, cosine and tangent",
    "right triangles",
    "inverse trig",
    "complementary angles",
    "cofunctions",
    "radians",
    "unit circle",
    "Pythagorean identity",
    "Desmos"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "practice",
   "builds_on": [
    "test-prep--sat--sat-math-4b-special-right-triangles",
    "test-prep--sat--sat-math-8b-arcs-sectors-and-angles",
    "test-prep--sat--sat-math-4c-similar-figures"
   ]
  },
  {
   "id": "test-prep--sat--sat-math-14-area-and-volume",
   "path": "test-prep/sat/SAT-Math-14-Area-and-Volume.html",
   "title": "SAT Math 18: Area and Volume",
   "description": "Reviews area and volume on the SAT: the area of a region bounded by graphs, volume as base area times height for prisms and cylinders, one third of that for pyramids and cones, working backward to a missing length, scale factors for length, area and volume, surface area, and diagonals inside a solid, with worked examples, skill practice, an SAT-style practice set, challenge questions, and an exit ticket.",
   "subject": "sat",
   "topic": "Math",
   "group": "Topic sheets",
   "order": 32,
   "levels": [
    "High School"
   ],
   "format": "Practice set",
   "tags": [
    "SAT",
    "math",
    "geometry",
    "area",
    "volume",
    "prisms",
    "cylinders",
    "pyramids",
    "cones",
    "spheres",
    "surface area",
    "scale factor",
    "area under a graph",
    "space diagonal",
    "Desmos"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "practice",
   "builds_on": [
    "test-prep--sat--sat-math-4-triangles",
    "test-prep--sat--sat-math-4c-similar-figures",
    "test-prep--sat--sat-math-2-quadratics",
    "test-prep--sat--sat-desmos-1-core-moves"
   ]
  },
  {
   "id": "test-prep--sat--sat-math-15-probability-and-two-way-tables",
   "path": "test-prep/sat/SAT-Math-15-Probability-and-Two-Way-Tables.html",
   "title": "SAT Math 19: Probability and Two-Way Tables",
   "description": "Reviews probability on the SAT with two-way tables at the center: reading cells, row totals and column totals, conditional probability (how \"given that\" and \"of the\" choose the total), the addition rule for \"or\" with a table and a Venn diagram, building a table from fractions, two picks with and without replacement, and probability from area, with worked examples, skill practice, an SAT-style practice set, challenge questions, and an exit ticket.",
   "subject": "sat",
   "topic": "Math",
   "group": "Topic sheets",
   "order": 33,
   "levels": [
    "High School"
   ],
   "format": "Practice set",
   "tags": [
    "SAT",
    "math",
    "probability",
    "two-way tables",
    "conditional probability",
    "given that",
    "relative frequency",
    "addition rule",
    "or probability",
    "complement",
    "independent events",
    "without replacement",
    "geometric probability"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "practice",
   "builds_on": [
    "test-prep--sat--sat-math-5-ratios-rates-proportions",
    "test-prep--sat--sat-math-6-percentages",
    "test-prep--sat--sat-desmos-1-core-moves"
   ]
  },
  {
   "id": "test-prep--sat--sat-math-12-radical-and-rational-equations",
   "path": "test-prep/sat/SAT-Math-12-Radical-and-Rational-Equations.html",
   "title": "SAT Math 20: Radical and Rational Equations",
   "description": "Reviews radical and rational equations on the SAT: isolating and squaring a radical, checking for extraneous solutions, adding and simplifying rational expressions, clearing denominators, excluded values, asymptotes, and consecutive integers, with worked examples, skill practice, an SAT-style practice set, challenge questions, and an exit ticket.",
   "subject": "sat",
   "topic": "Math",
   "group": "Topic sheets",
   "order": 34,
   "levels": [
    "High School"
   ],
   "format": "Practice set",
   "tags": [
    "SAT",
    "math",
    "radical equations",
    "extraneous solutions",
    "rational expressions",
    "rational equations",
    "excluded values",
    "asymptotes",
    "consecutive integers",
    "Desmos"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "practice",
   "builds_on": [
    "test-prep--sat--sat-math-2-quadratics",
    "test-prep--sat--sat-math-3-functions",
    "test-prep--sat--sat-math-9-polynomials-and-factoring"
   ]
  },
  {
   "id": "test-prep--sat--sat-math-17-studies-and-margin-of-error",
   "path": "test-prep/sat/SAT-Math-17-Studies-and-Margin-of-Error.html",
   "title": "SAT Math 21: Studies and Margin of Error",
   "description": "Reviews studies and samples on the SAT: populations and samples, parameters and statistics, random samples and bias, estimating a population count from a sample, margin of error as a range of plausible values, what observational studies and experiments let you conclude, and the names of the sampling methods, with worked examples, skill practice, an SAT-style practice set, challenge questions, and an exit ticket.",
   "subject": "sat",
   "topic": "Math",
   "group": "Topic sheets",
   "order": 35,
   "levels": [
    "High School"
   ],
   "format": "Practice set",
   "tags": [
    "SAT",
    "math",
    "statistics",
    "samples and populations",
    "random sampling",
    "sampling bias",
    "margin of error",
    "estimates from a sample",
    "observational studies",
    "experiments",
    "random assignment",
    "cause and effect",
    "sampling methods"
   ],
   "difficulty": "Core",
   "exams": [
    "SAT"
   ],
   "content": "practice",
   "builds_on": [
    "test-prep--sat--sat-math-16-center-spread-and-data-displays",
    "test-prep--sat--sat-math-5-ratios-rates-proportions",
    "test-prep--sat--sat-math-6-percentages"
   ]
  },
  {
   "id": "test-prep--sat--practice-sat-full-test",
   "path": "test-prep/sat/Practice-SAT-Full-Test.html",
   "title": "Full-Length Practice SAT",
   "description": "Full-length digital SAT practice test with two Reading & Writing modules and two Math modules, built-in Desmos, and an option to export all sections.",
   "subject": "sat",
   "topic": "Full-length practice",
   "order": 26,
   "levels": [
    "High School"
   ],
   "format": "Practice test",
   "tags": [
    "SAT",
    "full-length test",
    "reading & writing",
    "math",
    "Desmos",
    "practice test"
   ],
   "exams": [
    "SAT"
   ],
   "content": "practice",
   "builds_on": [
    "test-prep--sat-psat-diagnostic"
   ]
  },
  {
   "id": "test-prep--final-48-hours-sat-psat-act",
   "path": "test-prep/Final-48-Hours-SAT-PSAT-ACT.html",
   "title": "The Final 48 Hours: Your Test Day Checklist",
   "description": "A checklist for the two days before the SAT, PSAT, or ACT, with a clickable timeline: sleep, a final review of your revision bank, what to bring (ID first), test morning, your strategy during the test, and the two personal reminders you'll carry into the room. Pick your test and every section updates.",
   "subject": "sat",
   "topic": "The final 48 hours",
   "order": 27,
   "levels": [
    "High School"
   ],
   "format": "Checklist",
   "tags": [
    "SAT",
    "PSAT",
    "ACT",
    "test day",
    "night before",
    "sleep",
    "checklist",
    "revision bank",
    "personal reminders"
   ],
   "exams": [
    "SAT",
    "PSAT",
    "ACT"
   ],
   "variants": {
    "sat": {
     "suffix": "?test=sat",
     "note": "Opens set to the SAT"
    },
    "act": {
     "suffix": "?test=act",
     "note": "Opens set to the ACT"
    }
   },
   "content": "reference",
   "builds_on": [
    "test-prep--test-day-playbook-sat-psat-act"
   ]
  },
  {
   "id": "test-prep--sat--sat-skill-tree",
   "path": "test-prep/sat/SAT-Skill-Tree.html",
   "title": "SAT Skill Tree",
   "description": "See your SAT practice skill by skill. This page reads the answers your SAT Math, Grammar and Reading sheets saved in this browser, shows a level for each skill, and points to what to work on next.",
   "subject": "sat",
   "hidden": true,
   "topic": "Take the diagnostic",
   "order": 36,
   "levels": [
    "High School"
   ],
   "format": "Organizer",
   "tags": [
    "SAT",
    "skill tree",
    "progress",
    "study plan"
   ],
   "exams": [
    "SAT"
   ],
   "content": "reference"
  },
  {
   "id": "test-prep--sat--test-day-playbook-sat-psat",
   "path": "test-prep/sat/Test-Day-Playbook-SAT-PSAT.html",
   "title": "Test Day Playbook: SAT & PSAT",
   "description": "Interactive guide to test-day strategy for the SAT and PSAT using the CLEAR method, with a warm up, timers, flashcards, and Bluebook practice.",
   "subject": "sat",
   "hidden": true,
   "topic": "Test day",
   "order": 27,
   "levels": [
    "High School"
   ],
   "format": "Playbook",
   "tags": [
    "SAT",
    "PSAT",
    "test-taking strategy",
    "pacing",
    "Bluebook",
    "test day"
   ],
   "exams": [
    "SAT",
    "PSAT"
   ],
   "content": "theory",
   "builds_on": [
    "test-prep--sat--practice-sat-full-test"
   ]
  },
  {
   "id": "test-prep--act--act-grammar-1-transitions",
   "path": "test-prep/act/ACT-Grammar-1-Transitions.html",
   "title": "ACT Grammar 1: Transitions (LINK)",
   "description": "Teaches the LINK method for transition questions in ACT English, with a game plan, practice section, flashcards, and strategy tips.",
   "subject": "act",
   "topic": "English",
   "order": 1,
   "levels": [
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "ACT",
    "English",
    "grammar",
    "transitions",
    "LINK"
   ],
   "difficulty": "Core",
   "exams": [
    "ACT"
   ],
   "content": "theory+practice",
   "builds_on": []
  },
  {
   "id": "test-prep--act--act-grammar-2-sentence-boundaries",
   "path": "test-prep/act/ACT-Grammar-2-Sentence-Boundaries.html",
   "title": "ACT Grammar 2: Sentence Boundaries",
   "description": "Teaches how to choose the right punctuation between sentence parts on the ACT, with fragment checks, eliminating twins, three boundary patterns, and practice.",
   "subject": "act",
   "topic": "English",
   "order": 2,
   "levels": [
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "ACT",
    "English",
    "grammar",
    "sentence boundaries",
    "punctuation",
    "fragments"
   ],
   "difficulty": "Core",
   "exams": [
    "ACT"
   ],
   "content": "theory+practice",
   "builds_on": [
    "test-prep--act--act-grammar-1-transitions"
   ]
  },
  {
   "id": "test-prep--act--act-geometry-review",
   "path": "test-prep/act/ACT-Geometry-Review.html",
   "title": "ACT Math: Geometry Review",
   "description": "Reviews ACT geometry formulas for angles, triangles, polygons, circles, coordinate geometry, and trigonometry, with interactive diagrams and a mixed review.",
   "subject": "act",
   "topic": "Math",
   "order": 3,
   "levels": [
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "ACT",
    "math",
    "geometry",
    "circles",
    "triangles",
    "trigonometry"
   ],
   "difficulty": "Core",
   "exams": [
    "ACT"
   ],
   "content": "theory",
   "builds_on": []
  },
  {
   "id": "test-prep--act--act-stats-probability-review",
   "path": "test-prep/act/ACT-Stats-Probability-Review.html",
   "title": "ACT Math: Statistics & Probability Review",
   "description": "Reviews ACT formulas and concepts for data and graphs, center and spread, distributions, probability, and counting, with sliders and a mixed review.",
   "subject": "act",
   "topic": "Math",
   "order": 4,
   "levels": [
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "ACT",
    "math",
    "statistics",
    "probability",
    "distributions",
    "counting"
   ],
   "difficulty": "Core",
   "exams": [
    "ACT"
   ],
   "content": "theory",
   "builds_on": []
  },
  {
   "id": "test-prep--act--act-math-algebra-and-functions",
   "path": "test-prep/act/ACT-Math-Algebra-and-Functions.html",
   "title": "ACT Math: Algebra and Functions",
   "description": "Reviews linear equations and inequalities, slope and the equation of a line, systems of equations, systems of linear inequalities, quadratic equations, function notation and composition, exponent rules, and arithmetic and geometric sequences on the ACT, with worked examples, skill practice, an ACT-style practice set, challenge questions, and an exit ticket.",
   "subject": "act",
   "topic": "Math",
   "order": 5,
   "levels": [
    "High School"
   ],
   "format": "Practice set",
   "tags": [
    "ACT",
    "math",
    "algebra",
    "functions",
    "linear equations",
    "inequalities",
    "slope",
    "systems of equations",
    "quadratics",
    "function notation",
    "exponents",
    "sequences",
    "systems of inequalities",
    "Desmos"
   ],
   "difficulty": "Core",
   "exams": [
    "ACT"
   ],
   "content": "practice",
   "builds_on": []
  },
  {
   "id": "test-prep--act--act-math-trigonometry",
   "path": "test-prep/act/ACT-Math-Trigonometry.html",
   "title": "ACT Math: Trigonometry",
   "description": "Reviews sine, cosine and tangent in a right triangle, finding a side or an angle, moving from one ratio to the others, the sine and cosine of complementary angles, exact values and radians, the unit circle, graphs of sine and cosine, and the law of sines and the law of cosines on the ACT, with worked examples, skill practice, an ACT-style practice set, challenge questions, and an exit ticket.",
   "subject": "act",
   "topic": "Math",
   "order": 6,
   "levels": [
    "High School"
   ],
   "format": "Practice set",
   "tags": [
    "ACT",
    "math",
    "trigonometry",
    "SOH-CAH-TOA",
    "right triangles",
    "unit circle",
    "radians",
    "sine and cosine graphs",
    "law of sines",
    "law of cosines",
    "cofunctions",
    "Desmos"
   ],
   "difficulty": "Core",
   "exams": [
    "ACT"
   ],
   "content": "practice",
   "builds_on": []
  },
  {
   "id": "test-prep--act--act-math-complex-numbers-matrices-and-vectors",
   "path": "test-prep/act/ACT-Math-Complex-Numbers-Matrices-and-Vectors.html",
   "title": "ACT Math: Complex Numbers, Matrices and Vectors",
   "description": "Reviews powers of i, adding, multiplying and dividing complex numbers, the complex plane and absolute value, adding and multiplying matrices, the determinant of a 2 by 2 matrix, and vector components, sums and length on the ACT, with worked examples, skill practice, an ACT-style practice set, challenge questions, and an exit ticket.",
   "subject": "act",
   "topic": "Math",
   "order": 7,
   "levels": [
    "High School"
   ],
   "format": "Practice set",
   "tags": [
    "ACT",
    "math",
    "complex numbers",
    "imaginary unit",
    "conjugates",
    "complex plane",
    "matrices",
    "matrix multiplication",
    "determinant",
    "vectors",
    "magnitude",
    "Desmos"
   ],
   "difficulty": "Core",
   "exams": [
    "ACT"
   ],
   "content": "practice",
   "builds_on": []
  },
  {
   "id": "test-prep--act--act-math-exponents-radicals-and-logarithms",
   "path": "test-prep/act/ACT-Math-Exponents-Radicals-and-Logarithms.html",
   "title": "ACT Math: Exponents, Radicals and Logarithms",
   "description": "Reviews the exponent laws, scientific notation, fractional exponents, simplifying radicals, exponential equations with one base, growth and decay models, the meaning of a logarithm, the log laws, and radical equations on the ACT, with worked examples, skill practice, an ACT-style practice set, challenge questions, and an exit ticket.",
   "subject": "act",
   "topic": "Math",
   "order": 8,
   "levels": [
    "High School"
   ],
   "format": "Practice set",
   "tags": [
    "ACT",
    "math",
    "exponents",
    "exponent laws",
    "scientific notation",
    "rational exponents",
    "radicals",
    "exponential equations",
    "exponential growth",
    "exponential decay",
    "logarithms",
    "log laws",
    "radical equations",
    "Desmos"
   ],
   "difficulty": "Core",
   "exams": [
    "ACT"
   ],
   "content": "practice",
   "builds_on": []
  },
  {
   "id": "test-prep--act--act-math-probability-and-counting",
   "path": "test-prep/act/ACT-Math-Probability-and-Counting.html",
   "title": "ACT Math: Probability and Counting",
   "description": "Reviews the probability of one event, complements, \"and\" and \"or\" probabilities, two-way tables and conditional probability, the counting principle, permutations and combinations, and expected value on the ACT, with worked examples, skill practice, an ACT-style practice set, challenge questions, and an exit ticket.",
   "subject": "act",
   "topic": "Math",
   "order": 9,
   "levels": [
    "High School"
   ],
   "format": "Practice set",
   "tags": [
    "ACT",
    "math",
    "probability",
    "complement",
    "compound events",
    "two-way tables",
    "conditional probability",
    "Venn diagrams",
    "counting principle",
    "permutations",
    "combinations",
    "expected value",
    "Desmos"
   ],
   "difficulty": "Core",
   "exams": [
    "ACT"
   ],
   "content": "practice",
   "builds_on": []
  },
  {
   "id": "test-prep--act--act-math-statistics-and-data",
   "path": "test-prep/act/ACT-Math-Statistics-and-Data.html",
   "title": "ACT Math: Statistics and Data",
   "description": "Reviews mean, median and mode, the total behind an average, weighted averages, how a new value moves the mean and the median, reading tables and graphs, range and standard deviation, scatterplots with lines of best fit, quartiles and box plots, and samples and surveys on the ACT, with worked examples, skill practice, an ACT-style practice set, challenge questions, and an exit ticket.",
   "subject": "act",
   "topic": "Math",
   "order": 10,
   "levels": [
    "High School"
   ],
   "format": "Practice set",
   "tags": [
    "ACT",
    "math",
    "statistics",
    "mean",
    "median",
    "mode",
    "weighted average",
    "range",
    "standard deviation",
    "bar graphs",
    "dot plots",
    "circle graphs",
    "frequency tables",
    "stem-and-leaf plots",
    "scatterplots",
    "line of best fit",
    "quartiles",
    "box plots",
    "sampling",
    "Desmos"
   ],
   "difficulty": "Core",
   "exams": [
    "ACT"
   ],
   "content": "practice",
   "builds_on": []
  },
  {
   "id": "test-prep--act--act-math-ratios-rates-and-percents",
   "path": "test-prep/act/ACT-Math-Ratios-Rates-and-Percents.html",
   "title": "ACT Math: Ratios, Rates and Percents",
   "description": "Reviews ratios, proportions and unit rates, unit conversion, percent of a number, percent change and the multiplier, distance, rate and time, percent changes in a row, direct and inverse variation, working together, and mixtures on the ACT, with worked examples, skill practice, an ACT-style practice set, challenge questions, and an exit ticket.",
   "subject": "act",
   "topic": "Math",
   "order": 11,
   "levels": [
    "High School"
   ],
   "format": "Practice set",
   "tags": [
    "ACT",
    "math",
    "ratios",
    "proportions",
    "unit rates",
    "unit conversion",
    "percents",
    "percent change",
    "distance rate time",
    "average speed",
    "direct variation",
    "inverse variation",
    "work rates",
    "mixtures",
    "Desmos"
   ],
   "difficulty": "Core",
   "exams": [
    "ACT"
   ],
   "content": "practice",
   "builds_on": []
  },
  {
   "id": "test-prep--act--act-math-triangles-and-similar-figures",
   "path": "test-prep/act/ACT-Math-Triangles-and-Similar-Figures.html",
   "title": "ACT Math: Triangles and Similar Figures",
   "description": "Reviews angles on lines and parallel lines, angles in a triangle, the Pythagorean theorem and common triples, special right triangles, similar triangles, the area and perimeter of a triangle, the triangle inequality, how a scale factor changes perimeter and area, triangles that share a height, and the height to the hypotenuse of a right triangle on the ACT, with worked examples, skill practice, an ACT-style practice set, challenge questions, and an exit ticket.",
   "subject": "act",
   "topic": "Math",
   "order": 12,
   "levels": [
    "High School"
   ],
   "format": "Practice set",
   "tags": [
    "ACT",
    "math",
    "geometry",
    "triangles",
    "parallel lines",
    "angles",
    "Pythagorean theorem",
    "Pythagorean triples",
    "special right triangles",
    "similar triangles",
    "triangle area",
    "triangle inequality",
    "scale factor",
    "triangles with the same height",
    "altitude to the hypotenuse",
    "Desmos"
   ],
   "difficulty": "Core",
   "exams": [
    "ACT"
   ],
   "content": "practice",
   "builds_on": []
  },
  {
   "id": "test-prep--act--act-math-polygons-circles-and-solids",
   "path": "test-prep/act/ACT-Math-Polygons-Circles-and-Solids.html",
   "title": "ACT Math: Polygons, Circles and Solids",
   "description": "Reviews the area and perimeter of rectangles, parallelograms and trapezoids, composite figures, angles in polygons, the circumference and area of a circle, arcs and sectors, central and inscribed angles, the volume of prisms and cylinders, and surface area and the volume of cones, pyramids and spheres on the ACT, with worked examples, skill practice, an ACT-style practice set, challenge questions, and an exit ticket.",
   "subject": "act",
   "topic": "Math",
   "order": 13,
   "levels": [
    "High School"
   ],
   "format": "Practice set",
   "tags": [
    "ACT",
    "math",
    "geometry",
    "area",
    "perimeter",
    "parallelograms",
    "trapezoids",
    "composite figures",
    "polygons",
    "interior angles",
    "circles",
    "circumference",
    "arcs",
    "sectors",
    "inscribed angles",
    "volume",
    "surface area",
    "cylinders",
    "cones",
    "spheres",
    "Desmos"
   ],
   "difficulty": "Core",
   "exams": [
    "ACT"
   ],
   "content": "practice",
   "builds_on": []
  },
  {
   "id": "test-prep--act--act-math-coordinate-geometry-and-conics",
   "path": "test-prep/act/ACT-Math-Coordinate-Geometry-and-Conics.html",
   "title": "ACT Math: Coordinate Geometry and Conics",
   "description": "Reviews the distance between two points, the midpoint of a segment, the equation of a circle, completing the square for a circle, translations, reflections and rotations of points, parabolas in the plane, ellipses, and the area enclosed by lines on the ACT, with worked examples, skill practice, an ACT-style practice set, challenge questions, and an exit ticket.",
   "subject": "act",
   "topic": "Math",
   "order": 14,
   "levels": [
    "High School"
   ],
   "format": "Practice set",
   "tags": [
    "ACT",
    "math",
    "coordinate geometry",
    "distance formula",
    "midpoint",
    "circle equation",
    "completing the square",
    "translations",
    "reflections",
    "rotations",
    "parabolas",
    "vertex form",
    "ellipses",
    "conic sections",
    "area enclosed by lines",
    "Desmos"
   ],
   "difficulty": "Core",
   "exams": [
    "ACT"
   ],
   "content": "practice",
   "builds_on": []
  },
  {
   "id": "test-prep--act--act-math-quadratics-and-polynomials",
   "path": "test-prep/act/ACT-Math-Quadratics-and-Polynomials.html",
   "title": "ACT Math: Quadratics and Polynomials",
   "description": "Reviews multiplying polynomials, factoring, solving quadratic equations by factoring, the quadratic formula and the discriminant, zeros, factors and graphs, the maximum and minimum of a quadratic, rational expressions, absolute value equations and inequalities, where a line meets a parabola, and the remainder theorem on the ACT, with worked examples, skill practice, an ACT-style practice set, challenge questions, and an exit ticket.",
   "subject": "act",
   "topic": "Math",
   "order": 15,
   "levels": [
    "High School"
   ],
   "format": "Practice set",
   "tags": [
    "ACT",
    "math",
    "quadratics",
    "polynomials",
    "factoring",
    "quadratic formula",
    "discriminant",
    "zeros",
    "vertex",
    "parabolas",
    "rational expressions",
    "absolute value",
    "line and parabola",
    "sum and product of roots",
    "remainder theorem",
    "Desmos"
   ],
   "difficulty": "Core",
   "exams": [
    "ACT"
   ],
   "content": "practice",
   "builds_on": []
  },
  {
   "id": "test-prep--act--act-math-functions-and-graphs",
   "path": "test-prep/act/ACT-Math-Functions-and-Graphs.html",
   "title": "ACT Math: Functions and Graphs",
   "description": "Reviews reading the graph of a function, domain and range, shifting, reflecting and stretching a graph, piecewise functions, inverse functions, the end behavior of polynomials, and the asymptotes of rational functions on the ACT, with worked examples, skill practice, an ACT-style practice set, challenge questions, and an exit ticket.",
   "subject": "act",
   "topic": "Math",
   "order": 16,
   "levels": [
    "High School"
   ],
   "format": "Practice set",
   "tags": [
    "ACT",
    "math",
    "functions",
    "graphs",
    "domain",
    "range",
    "transformations",
    "shifts",
    "reflections",
    "piecewise functions",
    "inverse functions",
    "end behavior",
    "asymptotes",
    "rational functions",
    "Desmos"
   ],
   "difficulty": "Core",
   "exams": [
    "ACT"
   ],
   "content": "practice",
   "builds_on": []
  },
  {
   "id": "test-prep--act--act-math-number-properties",
   "path": "test-prep/act/ACT-Math-Number-Properties.html",
   "title": "ACT Math: Number Properties",
   "description": "Reviews factors and multiples, prime factorization, the greatest common factor and the least common multiple, even and odd integers, rational and irrational numbers, consecutive integers, operations defined by a new symbol, and remainders in repeating patterns on the ACT, with worked examples, skill practice, an ACT-style practice set, challenge questions, and an exit ticket.",
   "subject": "act",
   "topic": "Math",
   "order": 17,
   "levels": [
    "High School"
   ],
   "format": "Practice set",
   "tags": [
    "ACT",
    "math",
    "number properties",
    "factors",
    "multiples",
    "prime numbers",
    "prime factorization",
    "GCF",
    "LCM",
    "even and odd",
    "rational numbers",
    "irrational numbers",
    "consecutive integers",
    "defined operations",
    "remainders",
    "Desmos"
   ],
   "difficulty": "Core",
   "exams": [
    "ACT"
   ],
   "content": "practice",
   "builds_on": []
  },
  {
   "id": "test-prep--act--act-reading-one-passage-three-strategies",
   "path": "test-prep/act/ACT-Reading-One-Passage-Three-Strategies.html",
   "title": "ACT Reading: One Passage, Three Strategies",
   "description": "One original ACT-style passage and its nine questions, worked three ways: passage first, questions first, and paragraph by paragraph. For each question you tap the sentences that prove the answer, compare them with a model, and see why each other choice does not work. A Compare tab sets your time, score, and rating for each strategy side by side so you can choose an order of work.",
   "subject": "act",
   "topic": "Reading",
   "order": 18,
   "levels": [
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "ACT",
    "reading",
    "reading strategies",
    "evidence",
    "main idea",
    "inference",
    "words in context",
    "test strategy"
   ],
   "difficulty": "Core",
   "exams": [
    "ACT"
   ],
   "content": "theory+practice",
   "builds_on": []
  },
  {
   "id": "test-prep--act--act-science-1-chart-core-data-skills",
   "path": "test-prep/act/ACT-Science-1-CHART-Core-Data-Skills.html",
   "title": "ACT Science 1: Core Data Skills (CHART)",
   "description": "Teaches the CHART method for reading ACT Science passages, graphs, and tables, with a game plan, strategy tips, a timed practice section, and scoring.",
   "subject": "act",
   "topic": "Science",
   "order": 19,
   "levels": [
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "ACT",
    "science",
    "data interpretation",
    "graphs",
    "CHART",
    "test strategy"
   ],
   "difficulty": "Core",
   "exams": [
    "ACT"
   ],
   "content": "theory+practice",
   "builds_on": []
  },
  {
   "id": "test-prep--act--act-science-2-impact-advanced-question-types",
   "path": "test-prep/act/ACT-Science-2-IMPACT-Advanced-Question-Types.html",
   "title": "ACT Science 2: Advanced Question Types (IMPACT)",
   "description": "Covers harder ACT Science question types with the IMPACT method, including missing data, inference, counting, plugging in, and averages, plus timed practice and scoring.",
   "subject": "act",
   "topic": "Science",
   "order": 20,
   "levels": [
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "ACT",
    "science",
    "question types",
    "IMPACT",
    "data interpretation",
    "test strategy"
   ],
   "difficulty": "Challenge",
   "exams": [
    "ACT"
   ],
   "content": "theory+practice",
   "builds_on": [
    "test-prep--act--act-science-1-chart-core-data-skills"
   ]
  },
  {
   "id": "test-prep--sat-tutor-evaluation",
   "path": "test-prep/SAT-Tutor-Evaluation.html",
   "title": "Tutor Skills Evaluation",
   "description": "Timed tutor evaluation covering SAT Reading & Writing and Math, with Desmos, used to assess a tutor's skills in a single sitting.",
   "subject": "sat",
   "hidden": true,
   "topic": "For tutors",
   "order": 29,
   "levels": [
    "High School"
   ],
   "format": "Evaluation",
   "tags": [
    "SAT",
    "tutor evaluation",
    "reading & writing",
    "math",
    "tutoring"
   ],
   "exams": [
    "SAT"
   ],
   "content": "practice",
   "builds_on": []
  },
  {
   "id": "gre--gre-quant-formula-cards",
   "path": "gre/gre-quant-formula-cards.html",
   "title": "GRE Quant: Formula Sheet & Flash Cards",
   "description": "Memorize the 50 core GRE Quant formulas with a short list, a full formula reference, flash cards, and a review pile.",
   "subject": "gre",
   "topic": "Start here",
   "order": 1,
   "levels": [
    "College"
   ],
   "format": "Cheat sheet",
   "tags": [
    "gre quant",
    "formulas",
    "flashcards",
    "arithmetic",
    "algebra",
    "geometry"
   ],
   "exams": [
    "GRE"
   ],
   "content": "reference",
   "builds_on": []
  },
  {
   "id": "gre--gre-exponents-sheet",
   "path": "gre/gre-exponents-sheet.html",
   "title": "GRE Quant: Simplifying Exponents",
   "description": "Learn the exponent rules with two worked examples each, then build fluency with timed drills, GRE-style questions, challenge problems, and an exit ticket.",
   "subject": "gre",
   "topic": "Quant topic sheets",
   "order": 2,
   "levels": [
    "College"
   ],
   "format": "Study sheet",
   "tags": [
    "gre quant",
    "exponents",
    "powers",
    "algebra rules",
    "drills"
   ],
   "exams": [
    "GRE"
   ],
   "content": "theory+practice",
   "builds_on": [
    "gre--gre-quant-formula-cards"
   ]
  },
  {
   "id": "gre--gre-sequences-sheet",
   "path": "gre/gre-sequences-sheet.html",
   "title": "GRE Quant: Sequences",
   "description": "Translate between sequence rules and terms using worked examples, then practice with fluency drills, GRE-style questions, challenge problems, and an exit ticket.",
   "subject": "gre",
   "topic": "Quant topic sheets",
   "order": 3,
   "levels": [
    "College"
   ],
   "format": "Study sheet",
   "tags": [
    "gre quant",
    "sequences",
    "arithmetic sequences",
    "geometric sequences",
    "drills"
   ],
   "exams": [
    "GRE"
   ],
   "content": "theory+practice",
   "builds_on": [
    "gre--gre-quant-formula-cards"
   ]
  },
  {
   "id": "gre--gre-interest-sheet",
   "path": "gre/gre-interest-sheet.html",
   "title": "GRE Quant: Interest & Percent Change",
   "description": "Treat interest problems as percent change, with worked examples, fluency drills, GRE-style questions, challenge problems, and an exit ticket.",
   "subject": "gre",
   "topic": "Quant topic sheets",
   "order": 4,
   "levels": [
    "College"
   ],
   "format": "Study sheet",
   "tags": [
    "gre quant",
    "interest",
    "percent change",
    "compound interest",
    "drills"
   ],
   "exams": [
    "GRE"
   ],
   "content": "theory+practice",
   "builds_on": [
    "gre--gre-quant-formula-cards"
   ]
  },
  {
   "id": "gre--gre-circles-sheet",
   "path": "gre/gre-circles-sheet.html",
   "title": "GRE Quant: Circles",
   "description": "Learn the circle rules for radius, diameter, and central angles with worked examples, then practice using drills, GRE-style questions, and challenges.",
   "subject": "gre",
   "topic": "Quant topic sheets",
   "order": 5,
   "levels": [
    "College"
   ],
   "format": "Study sheet",
   "tags": [
    "gre quant",
    "circles",
    "arc and sector",
    "geometry",
    "drills"
   ],
   "exams": [
    "GRE"
   ],
   "content": "theory+practice",
   "builds_on": [
    "gre--gre-quant-formula-cards"
   ]
  },
  {
   "id": "gre--gre-triangles-sheet",
   "path": "gre/gre-triangles-sheet.html",
   "title": "GRE Quant: Triangles",
   "description": "Master eight triangle rules with worked examples, then practice using fluency drills, GRE-style questions, challenge problems, and an exit ticket.",
   "subject": "gre",
   "topic": "Quant topic sheets",
   "order": 6,
   "levels": [
    "College"
   ],
   "format": "Study sheet",
   "tags": [
    "gre quant",
    "triangles",
    "pythagorean theorem",
    "geometry",
    "drills"
   ],
   "exams": [
    "GRE"
   ],
   "content": "theory+practice",
   "builds_on": [
    "gre--gre-quant-formula-cards",
    "gre--gre-circles-sheet"
   ]
  },
  {
   "id": "gre--gre-targeted-practice-overlap-or",
   "path": "gre/gre-targeted-practice-overlap-or.html",
   "title": "GRE Targeted Practice: Overlap and “Or”",
   "description": "Practice two-group and three-group overlap, “or” probabilities from formulas and tables, and independent events with a formula sheet, 12 GRE-style questions with answer checking, and step-by-step solutions.",
   "subject": "gre",
   "topic": "Targeted practice",
   "order": 7,
   "levels": [
    "College"
   ],
   "format": "Practice set",
   "tags": [
    "gre quant",
    "overlapping groups",
    "venn diagrams",
    "probability",
    "or probability",
    "two-way tables",
    "independent events"
   ],
   "exams": [
    "GRE"
   ],
   "content": "practice",
   "builds_on": [
    "gre--gre-quant-formula-cards"
   ]
  },
  {
   "id": "gre--gre-targeted-practice-counting-probability",
   "path": "gre/gre-targeted-practice-counting-probability.html",
   "title": "GRE Targeted Practice: Counting and Probability",
   "description": "Practice ordered and unordered counting, teams with no names, at-least-one counts, probability with and without replacement, and divisors with a formula sheet, 12 GRE-style questions with answer checking, and step-by-step solutions.",
   "subject": "gre",
   "topic": "Targeted practice",
   "order": 8,
   "levels": [
    "College"
   ],
   "format": "Practice set",
   "tags": [
    "gre quant",
    "counting",
    "combinations",
    "permutations",
    "probability",
    "without replacement",
    "divisors"
   ],
   "exams": [
    "GRE"
   ],
   "content": "practice",
   "builds_on": [
    "gre--gre-quant-formula-cards"
   ]
  },
  {
   "id": "gre--gre-targeted-practice-geometry",
   "path": "gre/gre-targeted-practice-geometry.html",
   "title": "GRE Targeted Practice: Geometry Essentials",
   "description": "Practice special right triangles, parallelogram area, tangent lines, arc length, circles in the coordinate plane, and water-level volume with a formula sheet, 12 GRE-style questions with answer checking, and step-by-step solutions.",
   "subject": "gre",
   "topic": "Targeted practice",
   "order": 9,
   "levels": [
    "College"
   ],
   "format": "Practice set",
   "tags": [
    "gre quant",
    "geometry",
    "special right triangles",
    "parallelograms",
    "tangent lines",
    "circles",
    "coordinate geometry",
    "volume"
   ],
   "exams": [
    "GRE"
   ],
   "content": "practice",
   "builds_on": [
    "gre--gre-quant-formula-cards",
    "gre--gre-circles-sheet",
    "gre--gre-triangles-sheet"
   ]
  },
  {
   "id": "gre--gre-essay-sheet",
   "path": "gre/GRE-Essay-Sheet.html",
   "title": "GRE Essay: The Issue Essay Roadmap",
   "description": "Learn what separates each Issue essay score, then use the architecture, prompt types, example and prompt banks, model essays, and drills to improve.",
   "subject": "gre",
   "topic": "Writing",
   "order": 10,
   "levels": [
    "College"
   ],
   "format": "Study guide",
   "tags": [
    "gre writing",
    "issue essay",
    "essay structure",
    "prompt bank",
    "model essays"
   ],
   "exams": [
    "GRE"
   ],
   "featured": 6,
   "content": "theory+practice",
   "builds_on": []
  },
  {
   "id": "gre--gre-practice-test-full",
   "path": "gre/GRE_Practice_Test_Full.html",
   "title": "Full-Length GRE Practice Test",
   "description": "Take a timed 54-question practice test covering Quantitative and Verbal Reasoning, then review your results.",
   "subject": "gre",
   "topic": "Full-length practice",
   "order": 11,
   "levels": [
    "College"
   ],
   "format": "Practice test",
   "tags": [
    "gre",
    "practice test",
    "quantitative reasoning",
    "verbal reasoning",
    "timed"
   ],
   "exams": [
    "GRE"
   ],
   "content": "practice",
   "builds_on": [
    "gre--gre-exponents-sheet",
    "gre--gre-triangles-sheet",
    "gre--gre-interest-sheet"
   ]
  },
  {
   "id": "algebra-foundations--algebra-foundations-5-multi-step-equations",
   "path": "algebra-foundations/Algebra-Foundations-5-Multi-Step-Equations.html",
   "title": "Algebra Foundations 5: Multi-Step Equations",
   "description": "Solve linear equations that take several moves: variables on both sides, parentheses, fractions and decimals, proportions, and the special cases with no solution or all real numbers. Each skill has a worked solution with one move per line, then 25 practice problems that check your answers, a mixed set, Find the Mistake, optional word problems, and an Exit Ticket.",
   "subject": "algebra-foundations",
   "topic": "Expressions and Equations",
   "order": 5,
   "levels": [
    "Foundations",
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "algebra foundations",
    "algebra 1",
    "multi-step equations",
    "linear equations",
    "solving equations",
    "variables on both sides",
    "distributive property",
    "negative in front of parentheses",
    "clearing fractions",
    "least common denominator",
    "decimals",
    "proportions",
    "cross-multiplication",
    "no solution",
    "all real numbers",
    "infinitely many solutions",
    "identity",
    "balance scale",
    "find the mistake",
    "word problems"
   ],
   "content": "theory+practice",
   "builds_on": [
    "algebra-foundations--algebra-foundations-2-fraction-operations",
    "algebra-foundations--algebra-foundations-3-expressions-evaluate-combine-distribute",
    "algebra-foundations--algebra-foundations-4-one-and-two-step-equations"
   ]
  },
  {
   "id": "algebra-foundations--algebra-foundations-1-signed-numbers-and-order-of-operations",
   "path": "algebra-foundations/Algebra-Foundations-1-Signed-Numbers-and-Order-of-Operations.html",
   "title": "Algebra Foundations 1: Signed Numbers and Order of Operations",
   "description": "Add, subtract, multiply and divide negative numbers, tell -3 squared from (-3) squared, and use the order of operations. Each skill has a worked example with one operation per line, then 25 practice problems that check your answers, a mixed set, Find the Mistake, optional word problems, and an Exit Ticket.",
   "subject": "algebra-foundations",
   "topic": "Numbers Algebra Runs On",
   "order": 1,
   "levels": [
    "Foundations",
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "algebra foundations",
    "pre-algebra",
    "algebra 1",
    "signed numbers",
    "negative numbers",
    "integers",
    "adding negatives",
    "subtracting negatives",
    "adding the opposite",
    "multiplying negatives",
    "dividing negatives",
    "exponents",
    "powers of negative numbers",
    "order of operations",
    "PEMDAS",
    "parentheses",
    "fraction bar",
    "number line",
    "find the mistake",
    "word problems"
   ],
   "content": "theory+practice",
   "builds_on": []
  },
  {
   "id": "algebra-foundations--algebra-foundations-2-fraction-operations",
   "path": "algebra-foundations/Algebra-Foundations-2-Fraction-Operations.html",
   "title": "Algebra Foundations 2: Fraction Operations",
   "description": "Simplify fractions, multiply and divide them, add and subtract them with a common denominator, and work with negative fractions. Each skill has worked examples with one step per line, then 25 practice problems that check your answers, a mixed set, Find the Mistake, optional word problems, and an Exit Ticket.",
   "subject": "algebra-foundations",
   "topic": "Numbers Algebra Runs On",
   "order": 2,
   "levels": [
    "Foundations",
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "algebra foundations",
    "pre-algebra",
    "algebra 1",
    "fractions",
    "fraction operations",
    "equivalent fractions",
    "simplifying fractions",
    "simplest form",
    "greatest common factor",
    "GCF",
    "multiplying fractions",
    "dividing fractions",
    "reciprocal",
    "adding fractions",
    "subtracting fractions",
    "common denominator",
    "least common multiple",
    "LCM",
    "least common denominator",
    "negative fractions",
    "fraction bars",
    "find the mistake",
    "word problems"
   ],
   "content": "theory+practice",
   "builds_on": [
    "algebra-foundations--algebra-foundations-1-signed-numbers-and-order-of-operations"
   ]
  },
  {
   "id": "algebra-foundations--algebra-foundations-3-expressions-evaluate-combine-distribute",
   "path": "algebra-foundations/Algebra-Foundations-3-Expressions-Evaluate-Combine-Distribute.html",
   "title": "Algebra Foundations 3: Expressions: Evaluate, Combine, Distribute",
   "description": "Substitute values with parentheses, combine like terms, distribute, and handle a minus sign in front of parentheses. Each skill has worked examples with one move per line, then 25 practice problems that check your answers, a mixed set, Find the Mistake, optional word problems, and an Exit Ticket.",
   "subject": "algebra-foundations",
   "topic": "Expressions and Equations",
   "order": 3,
   "levels": [
    "Foundations",
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "algebra foundations",
    "pre-algebra",
    "algebra 1",
    "expressions",
    "evaluating expressions",
    "substitution",
    "formulas",
    "terms",
    "coefficients",
    "constants",
    "like terms",
    "combining like terms",
    "simplifying expressions",
    "distributive property",
    "distributing a negative",
    "negative in front of parentheses",
    "algebra tiles",
    "find the mistake",
    "word problems"
   ],
   "content": "theory+practice",
   "builds_on": [
    "algebra-foundations--algebra-foundations-1-signed-numbers-and-order-of-operations"
   ]
  },
  {
   "id": "algebra-foundations--algebra-foundations-4-one-and-two-step-equations",
   "path": "algebra-foundations/Algebra-Foundations-4-One-and-Two-Step-Equations.html",
   "title": "Algebra Foundations 4: One- and Two-Step Equations",
   "description": "Solve one-step and two-step equations by undoing one operation at a time, with the same move on both sides: choose the inverse operation, solve one-step equations, solve two-step equations, and check an answer by substituting it. Each skill has a worked solution with one move per line, then 25 practice problems that check your answers, a mixed set, Find the Mistake, optional word problems, and an Exit Ticket.",
   "subject": "algebra-foundations",
   "topic": "Expressions and Equations",
   "order": 4,
   "levels": [
    "Foundations",
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "algebra foundations",
    "algebra 1",
    "pre-algebra",
    "one-step equations",
    "two-step equations",
    "solving equations",
    "inverse operations",
    "balance scale",
    "same operation on both sides",
    "negative coefficient",
    "checking a solution",
    "substitution",
    "find the mistake",
    "word problems"
   ],
   "content": "theory+practice",
   "builds_on": [
    "algebra-foundations--algebra-foundations-1-signed-numbers-and-order-of-operations",
    "algebra-foundations--algebra-foundations-3-expressions-evaluate-combine-distribute"
   ]
  },
  {
   "id": "algebra-foundations--algebra-foundations-6-rearranging-formulas",
   "path": "algebra-foundations/Algebra-Foundations-6-Rearranging-Formulas.html",
   "title": "Algebra Foundations 6: Rearranging Formulas",
   "description": "Solve a formula for one of its variables: in one move, in several moves, and when the variable sits in a fraction or a denominator. The formulas come from science, geometry and money, such as d = rt, y = mx + b and A = (1/2)bh. Each skill has a worked solution with one move per line, then 25 practice problems that check your answers, a mixed set, Find the Mistake, optional word problems, and an Exit Ticket.",
   "subject": "algebra-foundations",
   "topic": "Expressions and Equations",
   "order": 6,
   "levels": [
    "Foundations",
    "High School"
   ],
   "format": "Interactive worksheet",
   "tags": [
    "algebra foundations",
    "algebra 1",
    "rearranging formulas",
    "literal equations",
    "solving for a variable",
    "formulas",
    "inverse operations",
    "same operation on both sides",
    "clearing fractions",
    "variable in the denominator",
    "slope-intercept form",
    "physics formulas",
    "chemistry formulas",
    "find the mistake",
    "word problems"
   ],
   "content": "theory+practice",
   "builds_on": [
    "algebra-foundations--algebra-foundations-3-expressions-evaluate-combine-distribute",
    "algebra-foundations--algebra-foundations-4-one-and-two-step-equations"
   ]
  }
 ],
 "content_types": [
  {
   "key": "theory",
   "label": "Theory",
   "blurb": "Explains the ideas; little or no practice"
  },
  {
   "key": "theory+practice",
   "label": "Theory + practice",
   "blurb": "Explains, then drills with checking"
  },
  {
   "key": "practice",
   "label": "Practice",
   "blurb": "Problems, tests, or diagnostics only"
  },
  {
   "key": "reference",
   "label": "Reference",
   "blurb": "Formulas, comparisons, cheat sheets"
  }
 ]
};
