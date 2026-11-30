"""
Ngân hàng 3 đề thi Digital SAT hoàn chỉnh (mỗi đề 20 câu: 10 Reading & Writing + 10 Math)
cho ứng dụng let's skibidi SAT. Mọi đáp án Toán học đã được kiểm chứng chính xác.
"""
from typing import Any, Dict, List


def get_sat_exams() -> List[Dict[str, Any]]:
    return [
        # ======================================================================
        # DIGITAL SAT FULL PRACTICE TEST #1 (20 QUESTIONS: 10 RW + 10 MATH)
        # ======================================================================
        {
            "title": "Digital SAT Practice Test #1 — Full Diagnostic (RW + Math)",
            "exam_type": "SAT",
            "section": "Reading & Writing (10) + Math (10)",
            "difficulty": "Medium",
            "duration_minutes": 45,
            "description": "Đề Digital SAT hoàn chỉnh số 1 gồm 10 câu Reading & Writing (Words in Context, Craft & Structure, Conventions, Transitions) và 10 câu Math (Algebra, Advanced Math, Data, Geometry).",
            "questions": [
                # --- RW 1-10 ---
                {
                    "id": "s1_q1", "type": "mcq", "skill": "RW — Words in Context",
                    "passage": "Marine biologist Dr. Elena Rostova argued that coral reefs are far more ________ than previously assumed: after severe bleaching events in 2023, several shallow-water colonies regenerated within eighteen months.",
                    "prompt": "Which choice completes the text with the most logical and precise word?",
                    "options": ["A. resilient", "B. fragile", "C. obsolete", "D. uniform"],
                    "correct_answer": "A",
                    "explanation": "'Resilient' means able to recover quickly from hardship, matching the regeneration evidence."
                },
                {
                    "id": "s1_q2", "type": "mcq", "skill": "RW — Words in Context",
                    "passage": "Although the novelist's early short stories were praised for their sparse, understated prose, her latest trilogy is strikingly ________, filled with sprawling descriptions and ornate metaphors.",
                    "prompt": "Which choice completes the text with the most logical and precise word?",
                    "options": ["A. concise", "B. austere", "C. exuberant", "D. derivative"],
                    "correct_answer": "C",
                    "explanation": "The contrast word 'Although' opposes 'sparse, understated' with 'exuberant' (lavish, overflowing)."
                },
                {
                    "id": "s1_q3", "type": "mcq", "skill": "RW — Command of Evidence",
                    "passage": "Historians have long debated whether medieval guilds restricted technological innovation to protect artisans' wages. A new archival study of 14th-century Florentine silk guilds found that workshops adopting water-powered throwing mills received tax rebates from guild councils.",
                    "prompt": "Which finding from the archival study most directly weakens the claim that medieval guilds consistently suppressed innovation?",
                    "options": [
                        "A. Guild members paid annual dues to maintain shared warehouses.",
                        "B. Guild councils granted tax rebates to workshops adopting mechanized mills.",
                        "C. Silk exports declined briefly during a regional famine.",
                        "D. Apprentices trained for seven years before opening independent shops."
                    ],
                    "correct_answer": "B",
                    "explanation": "Granting tax rebates for adopting water-powered mills directly shows guilds incentivized—rather than suppressed—innovation."
                },
                {
                    "id": "s1_q4", "type": "mcq", "skill": "RW — Main Idea",
                    "passage": "Unlike honeybees, which rely on a single queen and large perennial hives, most of the world's 20,000 bee species are solitary. A solitary female builds her own nest in hollow stems or sandy soil, provisions each cell with pollen, and seals it without ever interacting with her offspring.",
                    "prompt": "Which choice best states the main idea of the text?",
                    "options": [
                        "A. Honeybees are more efficient pollinators than solitary bees.",
                        "B. Solitary bees outnumber honeybees in urban environments.",
                        "C. Most bee species live and nest independently rather than in large colonies.",
                        "D. Sandy soil is the only suitable habitat for solitary bees."
                    ],
                    "correct_answer": "C",
                    "explanation": "The passage contrasts colonial honeybees with the majority of bee species, which are solitary and nest independently."
                },
                {
                    "id": "s1_q5", "type": "mcq", "skill": "RW — Transitions",
                    "passage": "Early solar panels converted less than 6% of incoming sunlight into electricity, making them practical only for space satellites. ________, modern perovskite-silicon tandem cells have surpassed 33% efficiency in laboratory tests.",
                    "prompt": "Which choice completes the text with the most logical transition?",
                    "options": ["A. Similarly,", "B. Consequently,", "C. By contrast,", "D. For instance,"],
                    "correct_answer": "C",
                    "explanation": "'By contrast' signals the sharp difference between early 6% efficiency and modern 33%+ efficiency."
                },
                {
                    "id": "s1_q6", "type": "mcq", "skill": "RW — Transitions",
                    "passage": "Urban tree canopies lower street-level temperatures by shading asphalt surfaces and releasing moisture through transpiration. ________, neighborhoods with dense tree cover record significantly lower summer cooling costs.",
                    "prompt": "Which choice completes the text with the most logical transition?",
                    "options": ["A. Nevertheless,", "B. As a result,", "C. On the other hand,", "D. Granted,"],
                    "correct_answer": "B",
                    "explanation": "Lower summer cooling costs are a direct cause-and-effect consequence of cooler street temperatures."
                },
                {
                    "id": "s1_q7", "type": "mcq", "skill": "RW — Standard English Conventions (Boundaries)",
                    "passage": "Developed in 1969 by computer scientists at UCLA and Stanford, ARPANET laid the technical foundation for the modern ________ packet-switching architecture enabled independent networks to communicate reliably.",
                    "prompt": "Which choice completes the text so that it conforms to Standard English conventions?",
                    "options": ["A. internet, its", "B. internet; its", "C. internet its", "D. internet, which its"],
                    "correct_answer": "B",
                    "explanation": "Two independent clauses must be separated by a semicolon (';'), not joined by a comma splice."
                },
                {
                    "id": "s1_q8", "type": "mcq", "skill": "RW — Standard English Conventions (Subject-Verb)",
                    "passage": "A collection of rare botanical sketches drawn by Maria Sibylla Merian during her 1699 expedition to Suriname ________ currently on display at the Rijksmuseum.",
                    "prompt": "Which choice completes the text so that it conforms to Standard English conventions?",
                    "options": ["A. are", "B. were", "C. is", "D. have been"],
                    "correct_answer": "C",
                    "explanation": "The singular subject is 'A collection' (not 'sketches'), so the singular present verb 'is' is required."
                },
                {
                    "id": "s1_q9", "type": "mcq", "skill": "RW — Standard English Conventions (Modifiers)",
                    "passage": "Analyzing ice cores extracted from East Antarctica, ________ discovered trapped air bubbles dating back 800,000 years.",
                    "prompt": "Which choice completes the text so that it conforms to Standard English conventions?",
                    "options": [
                        "A. atmospheric carbon levels were measured by paleoclimatologists who",
                        "B. paleoclimatologists",
                        "C. the laboratory's mass spectrometer",
                        "D. ancient climate records"
                    ],
                    "correct_answer": "B",
                    "explanation": "The participial phrase 'Analyzing ice cores...' must immediately modify the doer of the action: 'paleoclimatologists'."
                },
                {
                    "id": "s1_q10", "type": "mcq", "skill": "RW — Rhetorical Synthesis",
                    "passage": "Notes: (1) The James Webb Space Telescope (JWST) observes primarily in infrared wavelengths. (2) Infrared light passes through dense cosmic dust clouds that block visible light. (3) Hubble observes mainly in visible and ultraviolet light.",
                    "prompt": "The student wants to explain why JWST can observe star-forming regions hidden from Hubble. Which choice most effectively uses the notes?",
                    "options": [
                        "A. Both JWST and Hubble are space telescopes that study distant galaxies.",
                        "B. Because JWST observes in infrared wavelengths that penetrate dense dust clouds, it can view star-forming regions obscured from Hubble's visible-light sensors.",
                        "C. Hubble observes ultraviolet light, whereas JWST was launched more recently.",
                        "D. Cosmic dust clouds contain gas and microscopic particles that form stars."
                    ],
                    "correct_answer": "B",
                    "explanation": "Choice B directly links JWST's infrared capability to penetrating dust clouds that block Hubble's visible light."
                },
                # --- MATH 11-20 ---
                {
                    "id": "s1_q11", "type": "mcq", "skill": "Math — Linear Equations",
                    "passage": "",
                    "prompt": "If 3(2x - 5) = 4x + 7, what is the value of x?",
                    "options": ["A. 6", "B. 9", "C. 11", "D. 14"],
                    "correct_answer": "C",
                    "explanation": "6x - 15 = 4x + 7 => 2x = 22 => x = 11."
                },
                {
                    "id": "s1_q12", "type": "mcq", "skill": "Math — Systems of Equations",
                    "passage": "",
                    "prompt": "In the system of equations: 2x + y = 17 and x - y = 4, what is the value of x + 2y?",
                    "options": ["A. 10", "B. 13", "C. 15", "D. 19"],
                    "correct_answer": "B",
                    "explanation": "Adding the equations gives 3x = 21 => x = 7. Then y = 7 - 4 = 3. So x + 2y = 7 + 6 = 13."
                },
                {
                    "id": "s1_q13", "type": "mcq", "skill": "Math — Quadratic Functions",
                    "passage": "",
                    "prompt": "The function f(x) = x² - 8x + 19 reaches its minimum value at x = h. What is f(h)?",
                    "options": ["A. 3", "B. 4", "C. 11", "D. 19"],
                    "correct_answer": "A",
                    "explanation": "Vertex h = -b/(2a) = 8/2 = 4. f(4) = 16 - 32 + 19 = 3."
                },
                {
                    "id": "s1_q14", "type": "mcq", "skill": "Math — Exponential Growth",
                    "passage": "",
                    "prompt": "A bacteria culture starts with 500 cells and doubles every 3 hours. How many cells will be present after 12 hours?",
                    "options": ["A. 2,000", "B. 4,000", "C. 8,000", "D. 16,000"],
                    "correct_answer": "C",
                    "explanation": "12 / 3 = 4 doubling periods. 500 * 2^4 = 500 * 16 = 8,000."
                },
                {
                    "id": "s1_q15", "type": "mcq", "skill": "Math — Percentages",
                    "passage": "",
                    "prompt": "A laptop's price is reduced by 20% during a sale, and then an additional 10% discount is applied to the sale price. If the final price is $720, what was the original price?",
                    "options": ["A. $950", "B. $1,000", "C. $1,028", "D. $1,080"],
                    "correct_answer": "B",
                    "explanation": "Original * 0.80 * 0.90 = 0.72 * Original = 720 => Original = 720 / 0.72 = $1,000."
                },
                {
                    "id": "s1_q16", "type": "mcq", "skill": "Math — Probability & Sets",
                    "passage": "A survey of 200 students found that 120 study Python, 90 study Economics, and 40 study both.",
                    "prompt": "If one student is selected at random, what is the probability they study neither subject?",
                    "options": ["A. 0.15", "B. 0.20", "C. 0.25", "D. 0.30"],
                    "correct_answer": "A",
                    "explanation": "|P ∪ E| = 120 + 90 - 40 = 170. Neither = 30. Probability = 30/200 = 0.15."
                },
                {
                    "id": "s1_q17", "type": "mcq", "skill": "Math — Linear Slope & Intercept",
                    "passage": "",
                    "prompt": "Line k passes through points (2, 5) and (6, 17). What is the y-intercept of line k?",
                    "options": ["A. -3", "B. -1", "C. 1", "D. 3"],
                    "correct_answer": "B",
                    "explanation": "Slope m = (17 - 5)/(6 - 2) = 12/4 = 3. Using (2, 5): 5 = 3(2) + b => b = -1."
                },
                {
                    "id": "s1_q18", "type": "mcq", "skill": "Math — Polynomials & Factoring",
                    "passage": "",
                    "prompt": "If x² - 5x - 14 = 0 and x > 0, what is the value of x² + 1?",
                    "options": ["A. 5", "B. 15", "C. 50", "D. 65"],
                    "correct_answer": "C",
                    "explanation": "(x - 7)(x + 2) = 0. Since x > 0, x = 7. Thus x² + 1 = 49 + 1 = 50."
                },
                {
                    "id": "s1_q19", "type": "mcq", "skill": "Math — Geometry (Right Triangles)",
                    "passage": "",
                    "prompt": "In right triangle ABC, angle B = 90°, AB = 6, and BC = 8. What is the value of sin(A)?",
                    "options": ["A. 0.6", "B. 0.75", "C. 0.8", "D. 1.25"],
                    "correct_answer": "C",
                    "explanation": "Hypotenuse AC = sqrt(6² + 8²) = 10. sin(A) = opposite/hypotenuse = BC/AC = 8/10 = 0.8."
                },
                {
                    "id": "s1_q20", "type": "mcq", "skill": "Math — Circles",
                    "passage": "",
                    "prompt": "A circle in the xy-plane has equation (x - 3)² + (y + 4)² = 49. What is the area of this circle?",
                    "options": ["A. 7π", "B. 14π", "C. 49π", "D. 98π"],
                    "correct_answer": "C",
                    "explanation": "r² = 49, so Area = πr² = 49π."
                }
            ]
        },

        # ======================================================================
        # DIGITAL SAT FULL PRACTICE TEST #2 (20 QUESTIONS: 10 RW + 10 MATH)
        # ======================================================================
        {
            "title": "Digital SAT Practice Test #2 — Upper-Intermediate (RW + Math)",
            "exam_type": "SAT",
            "section": "Reading & Writing (10) + Math (10)",
            "difficulty": "Medium-Hard",
            "duration_minutes": 45,
            "description": "Đề Digital SAT hoàn chỉnh số 2 tập trung vào suy luận học thuật, ngữ pháp nâng cao và Đại số/Hàm số/Xác suất mức 1350–1500+.",
            "questions": [
                {
                    "id": "s2_q1", "type": "mcq", "skill": "RW — Words in Context",
                    "passage": "Because the newly discovered manuscript lacked both a signature and a date, literary scholars could only ________ about its author's identity.",
                    "prompt": "Which choice completes the text with the most logical and precise word?",
                    "options": ["A. verify", "B. speculate", "C. corroborate", "D. decree"],
                    "correct_answer": "B",
                    "explanation": "Without signature or date, scholars can only 'speculate' (form theories without firm evidence)."
                },
                {
                    "id": "s2_q2", "type": "mcq", "skill": "RW — Words in Context",
                    "passage": "Far from being a ________ phenomenon, bioluminescence has evolved independently at least forty times across fish, fungi, insects, and marine invertebrates.",
                    "prompt": "Which choice completes the text with the most logical and precise word?",
                    "options": ["A. pervasive", "B. singular", "C. recurring", "D. luminous"],
                    "correct_answer": "B",
                    "explanation": "'Far from being singular' contrasts with evolving independently at least forty times."
                },
                {
                    "id": "s2_q3", "type": "mcq", "skill": "RW — Inference",
                    "passage": "Economists studying remote work noticed that when firms switched to hybrid schedules, mid-career employees maintained productivity, whereas newly hired junior staff took 30% longer to reach independent performance benchmarks because informal desk-side mentoring declined.",
                    "prompt": "Which conclusion is most logically supported by the passage?",
                    "options": [
                        "A. Hybrid work reduces productivity equally across all experience levels.",
                        "B. Junior employees benefit disproportionately from informal in-person guidance.",
                        "C. Mid-career employees prefer working exclusively from the office.",
                        "D. Remote work eliminates the need for formal onboarding programs."
                    ],
                    "correct_answer": "B",
                    "explanation": "The slowdown among junior hires is attributed directly to the decline in informal desk-side mentoring."
                },
                {
                    "id": "s2_q4", "type": "mcq", "skill": "RW — Text Structure & Purpose",
                    "passage": "In 1928, Alexander Fleming noticed a mold contaminating a Petri dish had dissolved surrounding bacteria. Yet penicillin remained a laboratory curiosity for over a decade until Howard Florey and Ernst Chain developed mass-purification methods in 1940.",
                    "prompt": "Which choice best describes the function of the second sentence?",
                    "options": [
                        "A. It disputes Fleming's role in identifying penicillin.",
                        "B. It explains why penicillin was ineffective against certain bacteria.",
                        "C. It highlights the gap between initial discovery and practical medical production.",
                        "D. It compares penicillin with earlier herbal remedies."
                    ],
                    "correct_answer": "C",
                    "explanation": "The second sentence emphasizes that practical use required Florey and Chain's purification work over a decade later."
                },
                {
                    "id": "s2_q5", "type": "mcq", "skill": "RW — Transitions",
                    "passage": "Lithium-ion batteries offer high energy density for electric vehicles. ________, mining lithium consumes substantial groundwater in arid regions such as Chile's Atacama Desert.",
                    "prompt": "Which choice completes the text with the most logical transition?",
                    "options": ["A. Furthermore,", "B. However,", "C. Therefore,", "D. Specifically,"],
                    "correct_answer": "B",
                    "explanation": "'However' introduces the environmental drawback contrasting with the technical advantage."
                },
                {
                    "id": "s2_q6", "type": "mcq", "skill": "RW — Standard English Conventions (Punctuation)",
                    "passage": "Architect Zaha Hadid—renowned for sweeping curves that defied rigid modernist ________ the first woman to receive the Pritzker Architecture Prize in 2004.",
                    "prompt": "Which choice completes the text so that it conforms to Standard English conventions?",
                    "options": ["A. grids—became", "B. grids, became", "C. grids; became", "D. grids became"],
                    "correct_answer": "A",
                    "explanation": "A nonessential parenthetical opened with an em-dash ('—renowned...') must be closed with a matching em-dash ('grids—')."
                },
                {
                    "id": "s2_q7", "type": "mcq", "skill": "RW — Standard English Conventions (Pronouns)",
                    "passage": "When a software team adopts automated regression testing, ________ can detect unintended bugs before releasing updates to users.",
                    "prompt": "Which choice completes the text so that it conforms to Standard English conventions?",
                    "options": ["A. they", "B. it", "C. those", "D. we"],
                    "correct_answer": "B",
                    "explanation": "'A software team' is a singular collective noun in SAT Standard English, matching the singular pronoun 'it'."
                },
                {
                    "id": "s2_q8", "type": "mcq", "skill": "RW — Standard English Conventions (Verb Tense)",
                    "passage": "By the time the Voyager 1 spacecraft crossed the heliopause in 2012, it ________ through the solar system for nearly thirty-five years.",
                    "prompt": "Which choice completes the text so that it conforms to Standard English conventions?",
                    "options": ["A. travels", "B. will travel", "C. had been traveling", "D. is traveling"],
                    "correct_answer": "C",
                    "explanation": "Past perfect progressive ('had been traveling') describes an ongoing action completed prior to a past point (2012)."
                },
                {
                    "id": "s2_q9", "type": "mcq", "skill": "RW — Command of Quantitative Evidence",
                    "passage": "A city transit report compared average weekday ridership before and after installing dedicated bus lanes: Route 12 rose from 8,000 to 11,200 riders (+40%), while Route 7 (without dedicated lanes) stayed flat at 9,500 riders.",
                    "prompt": "Which claim is directly supported by the data?",
                    "options": [
                        "A. Dedicated bus lanes increased ridership on Route 12 by 40%, whereas the control route saw no growth.",
                        "B. Route 7 had fewer total riders than Route 12 before the upgrade.",
                        "C. Bus lane installation reduced subway ridership by 40%.",
                        "D. Dedicated bus lanes eliminated traffic congestion citywide."
                    ],
                    "correct_answer": "A",
                    "explanation": "Route 12 grew from 8,000 to 11,200 (+40%) while Route 7 remained unchanged at 9,500."
                },
                {
                    "id": "s2_q10", "type": "mcq", "skill": "RW — Rhetorical Synthesis",
                    "passage": "Notes: (1) Mycelium is the root-like network of fungi. (2) Companies grow mycelium on agricultural waste to create biodegradable packaging. (3) Unlike expanded polystyrene foam, mycelium packaging decomposes in soil within 45 days.",
                    "prompt": "The student wants to emphasize an environmental advantage of mycelium packaging over polystyrene. Which choice is best?",
                    "options": [
                        "A. Mycelium is a root-like fungal network grown on farm waste.",
                        "B. Unlike polystyrene foam, mycelium packaging grown from agricultural waste breaks down naturally in soil within 45 days.",
                        "C. Packaging companies use both polystyrene foam and fungal networks.",
                        "D. Agricultural waste is widely available for industrial manufacturing."
                    ],
                    "correct_answer": "B",
                    "explanation": "Choice B directly contrasts mycelium's 45-day biodegradability with polystyrene foam."
                },
                # --- MATH 11-20 ---
                {
                    "id": "s2_q11", "type": "mcq", "skill": "Math — Linear Inequalities",
                    "passage": "",
                    "prompt": "If 5x - 9 <= 2x + 12, what is the greatest possible integer value of x?",
                    "options": ["A. 5", "B. 6", "C. 7", "D. 8"],
                    "correct_answer": "C",
                    "explanation": "3x <= 21 => x <= 7. The greatest integer is 7."
                },
                {
                    "id": "s2_q12", "type": "mcq", "skill": "Math — No Solution Systems",
                    "passage": "",
                    "prompt": "For what value of k does the system 4x - 6y = 10 and kx - 9y = 12 have no solution?",
                    "options": ["A. 4", "B. 6", "C. 8", "D. 12"],
                    "correct_answer": "B",
                    "explanation": "Parallel lines require k/4 = -9/-6 = 3/2 => k = 6 (and 12/10 != 3/2, confirming no solution)."
                },
                {
                    "id": "s2_q13", "type": "mcq", "skill": "Math — Discriminant",
                    "passage": "",
                    "prompt": "The quadratic equation x² + bx + 16 = 0 has exactly one real solution. If b > 0, what is the value of b?",
                    "options": ["A. 4", "B. 8", "C. 16", "D. 32"],
                    "correct_answer": "B",
                    "explanation": "Discriminant b² - 4(1)(16) = 0 => b² = 64 => b = 8 (since b > 0)."
                },
                {
                    "id": "s2_q14", "type": "mcq", "skill": "Math — Function Composition",
                    "passage": "",
                    "prompt": "If f(x) = 2x + 3 and g(x) = x² - 1, what is the value of f(g(3))?",
                    "options": ["A. 17", "B. 19", "C. 21", "D. 80"],
                    "correct_answer": "B",
                    "explanation": "g(3) = 9 - 1 = 8. Then f(8) = 2(8) + 3 = 19."
                },
                {
                    "id": "s2_q15", "type": "mcq", "skill": "Math — Rational Expressions",
                    "passage": "",
                    "prompt": "If (x² - 9) / (x - 3) = 11 for x != 3, what is the value of x?",
                    "options": ["A. 6", "B. 8", "C. 11", "D. 14"],
                    "correct_answer": "B",
                    "explanation": "(x - 3)(x + 3)/(x - 3) = x + 3 = 11 => x = 8."
                },
                {
                    "id": "s2_q16", "type": "mcq", "skill": "Math — Mean & Median",
                    "passage": "",
                    "prompt": "The average (arithmetic mean) of five numbers is 18. If four of the numbers are 12, 15, 20, and 25, what is the fifth number?",
                    "options": ["A. 16", "B. 18", "C. 20", "D. 22"],
                    "correct_answer": "B",
                    "explanation": "Total sum = 5 * 18 = 90. Sum of four = 12 + 15 + 20 + 25 = 72. Fifth = 90 - 72 = 18."
                },
                {
                    "id": "s2_q17", "type": "mcq", "skill": "Math — Rates & Proportions",
                    "passage": "",
                    "prompt": "A train travels 180 miles in 2.5 hours. At the same constant speed, how many miles will it travel in 4 hours?",
                    "options": ["A. 240", "B. 270", "C. 288", "D. 320"],
                    "correct_answer": "C",
                    "explanation": "Speed = 180 / 2.5 = 72 mph. Distance in 4 hours = 72 * 4 = 288 miles."
                },
                {
                    "id": "s2_q18", "type": "mcq", "skill": "Math — Exponents",
                    "passage": "",
                    "prompt": "If 2^(3x - 1) = 32, what is the value of x?",
                    "options": ["A. 1", "B. 2", "C. 3", "D. 4"],
                    "correct_answer": "B",
                    "explanation": "32 = 2^5, so 3x - 1 = 5 => 3x = 6 => x = 2."
                },
                {
                    "id": "s2_q19", "type": "mcq", "skill": "Math — Geometry (Similar Triangles)",
                    "passage": "",
                    "prompt": "Triangle PQR is similar to triangle XYZ, with side PQ corresponding to XY. If PQ = 5, XY = 15, and the area of triangle PQR is 12, what is the area of triangle XYZ?",
                    "options": ["A. 36", "B. 72", "C. 108", "D. 144"],
                    "correct_answer": "C",
                    "explanation": "Linear scale factor k = 15/5 = 3. Area scales by k² = 9, so Area = 12 * 9 = 108."
                },
                {
                    "id": "s2_q20", "type": "mcq", "skill": "Math — Volume of Cylinder",
                    "passage": "",
                    "prompt": "A right circular cylinder has radius 4 cm and height 10 cm. What is its volume in cubic centimeters?",
                    "options": ["A. 40π", "B. 80π", "C. 160π", "D. 400π"],
                    "correct_answer": "C",
                    "explanation": "V = πr²h = π(4²)(10) = 160π."
                }
            ]
        },

        # ======================================================================
        # DIGITAL SAT FULL PRACTICE TEST #3 — HARD MODULE (1550+ TARGET)
        # ======================================================================
        {
            "title": "Digital SAT Practice Test #3 — Hard Module (Target 1500+)",
            "exam_type": "SAT",
            "section": "Hard Module RW (10) + Hard Math (10)",
            "difficulty": "Hard",
            "duration_minutes": 45,
            "description": "Đề Digital SAT nâng cao mô phỏng Module 2 Hard giúp luyện mục tiêu 1500–1600, gồm câu từ vựng học thuật, suy luận khoa học, phương trình bậc 2 chứa tham số và lượng giác.",
            "questions": [
                {
                    "id": "s3_q1", "type": "mcq", "skill": "RW — Words in Context (Hard)",
                    "passage": "Critics initially dismissed the symphony as overly ________, arguing that its abrupt key changes and fragmented motifs lacked the seamless continuity expected of Romantic compositions.",
                    "prompt": "Which choice completes the text with the most logical and precise word?",
                    "options": ["A. disjointed", "B. harmonious", "C. placid", "D. conventional"],
                    "correct_answer": "A",
                    "explanation": "'Disjointed' matches 'abrupt key changes', 'fragmented motifs', and lacking continuity."
                },
                {
                    "id": "s3_q2", "type": "mcq", "skill": "RW — Words in Context (Hard)",
                    "passage": "Rather than ________ the committee's concerns, the CEO's vague answers only deepened skepticism among board members.",
                    "prompt": "Which choice completes the text with the most logical and precise word?",
                    "options": ["A. exacerbating", "B. allaying", "C. provoking", "D. amplifying"],
                    "correct_answer": "B",
                    "explanation": "'Allaying' means calming or relieving concerns, contrasting with 'deepened skepticism'."
                },
                {
                    "id": "s3_q3", "type": "mcq", "skill": "RW — Scientific Hypothesis Evaluation",
                    "passage": "Botanists hypothesized that alpine plants grow shorter at higher elevations solely because colder temperatures slow cell division. However, when seeds from 3,200-meter populations were planted in warm lowland greenhouses, they still grew significantly shorter than lowland relatives.",
                    "prompt": "What does the greenhouse experiment imply about the botanists' original hypothesis?",
                    "options": [
                        "A. Cold temperature alone does not explain the plants' short stature; genetic adaptation also plays a role.",
                        "B. Lowland plants cannot survive at 3,200 meters.",
                        "C. Greenhouse lighting prevents normal cell division in alpine species.",
                        "D. High-elevation soils contain more nutrients than lowland soils."
                    ],
                    "correct_answer": "A",
                    "explanation": "Remaining short even in warm greenhouses shows inherited/genetic factors beyond immediate temperature."
                },
                {
                    "id": "s3_q4", "type": "mcq", "skill": "RW — Cross-Text Connections",
                    "passage": "Text 1: Philosopher A argues that algorithmic curation narrows civic discourse by trapping users in ideological echo chambers. Text 2: Empirical audits by Researcher B found that most social media users actually encounter more ideologically diverse news links online than through offline conversations.",
                    "prompt": "How would Researcher B (Text 2) most likely respond to Philosopher A (Text 1)?",
                    "options": [
                        "A. By agreeing that online algorithms eliminate all diverse viewpoints.",
                        "B. By noting that empirical data challenges the assumption that online feeds are less diverse than offline interactions.",
                        "C. By arguing that offline conversations should be regulated by algorithms.",
                        "D. By proving that users never click on links shared by friends."
                    ],
                    "correct_answer": "B",
                    "explanation": "Researcher B's empirical findings directly challenge Philosopher A's echo-chamber assumption."
                },
                {
                    "id": "s3_q5", "type": "mcq", "skill": "RW — Transitions (Hard)",
                    "passage": "The island's native songbird population declined steeply after invasive rats arrived in 1980. ________, following a decade-long eradication campaign, ornithologists recorded the highest nesting density in forty years.",
                    "prompt": "Which choice completes the text with the most logical transition?",
                    "options": ["A. Likewise,", "B. Subsequently,", "C. In other words,", "D. Admittedly,"],
                    "correct_answer": "B",
                    "explanation": "'Subsequently' signals chronological progression to the later recovery after eradication."
                },
                {
                    "id": "s3_q6", "type": "mcq", "skill": "RW — Standard English Conventions (Colons)",
                    "passage": "Neuroscientist Dr. Mei Lin identified a surprising driver of memory ________ brief, ten-second wakeful pauses immediately after learning a motor skill allow the hippocampus to replay the sequence at twenty times normal speed.",
                    "prompt": "Which choice completes the text so that it conforms to Standard English conventions?",
                    "options": ["A. consolidation:", "B. consolidation,", "C. consolidation; because", "D. consolidation"],
                    "correct_answer": "A",
                    "explanation": "A colon properly introduces an explanation/elaboration of the 'surprising driver of memory consolidation'."
                },
                {
                    "id": "s3_q7", "type": "mcq", "skill": "RW — Standard English Conventions (Parallelism)",
                    "passage": "Effective climate resilience plans require upgrading coastal levees, restoring tidal wetlands, and ________ emergency power microgrids.",
                    "prompt": "Which choice completes the text so that it conforms to Standard English conventions?",
                    "options": ["A. to expand", "B. expanding", "C. expansion of", "D. they expand"],
                    "correct_answer": "B",
                    "explanation": "Parallel gerund structure: 'upgrading..., restoring..., and expanding...'."
                },
                {
                    "id": "s3_q8", "type": "mcq", "skill": "RW — Standard English Conventions (Possessives)",
                    "passage": "The two ________ joint expedition mapped previously uncharted hydrothermal vents along the Mid-Atlantic Ridge.",
                    "prompt": "Which choice completes the text so that it conforms to Standard English conventions?",
                    "options": ["A. universities", "B. university's", "C. universities'", "D. universitys'"],
                    "correct_answer": "C",
                    "explanation": "Plural possessive of 'universities' is 'universities'' (matching 'The two...')."
                },
                {
                    "id": "s3_q9", "type": "mcq", "skill": "RW — Logical Completion",
                    "passage": "Because deep-sea anglerfish live where sunlight never penetrates, energy-intensive vision offers little survival advantage. Consequently, evolutionary biologists expect that over millions of years, genes responsible for color vision in these species would ________.",
                    "prompt": "Which choice most logically completes the text?",
                    "options": [
                        "A. become increasingly specialized for detecting ultraviolet rays",
                        "B. accumulate mutations and gradually lose function",
                        "C. double in number to compensate for darkness",
                        "D. migrate to unrelated shallow-water fish"
                    ],
                    "correct_answer": "B",
                    "explanation": "Without selective pressure to maintain costly vision genes in total darkness, those genes degrade via mutations."
                },
                {
                    "id": "s3_q10", "type": "mcq", "skill": "RW — Rhetorical Synthesis (Hard)",
                    "passage": "Notes: (1) Roman concrete mixed volcanic ash with lime and seawater. (2) Seawater reacted with ash to form interlocking minerals that self-heal tiny cracks. (3) Modern Portland cement lacks this self-healing chemistry and typically degrades within 50–100 years in marine settings.",
                    "prompt": "The student wants to explain why ancient Roman harbor structures outlast modern marine concrete. Which choice is best?",
                    "options": [
                        "A. Roman builders used seawater, whereas modern engineers use Portland cement.",
                        "B. Unlike modern Portland cement, Roman concrete's volcanic ash reacts with seawater to form crack-sealing minerals, enabling harbors to endure for millennia.",
                        "C. Modern marine structures typically last between 50 and 100 years.",
                        "D. Volcanic ash was widely available near ancient Italian ports."
                    ],
                    "correct_answer": "B",
                    "explanation": "Choice B directly explains the chemical self-healing mechanism that accounts for Roman concrete's superior durability."
                },
                # --- HARD MATH 11-20 ---
                {
                    "id": "s3_q11", "type": "mcq", "skill": "Math — Sum of Roots (Vieta's Formulas)",
                    "passage": "",
                    "prompt": "What is the sum of all solutions to the equation 3x² - 15x + 7 = 0?",
                    "options": ["A. -5", "B. 7/3", "C. 5", "D. 15"],
                    "correct_answer": "C",
                    "explanation": "By Vieta's formulas, sum of roots = -b/a = -(-15)/3 = 5 (and discriminant 225 - 84 > 0 confirms real roots)."
                },
                {
                    "id": "s3_q12", "type": "mcq", "skill": "Math — Absolute Value Equations",
                    "passage": "",
                    "prompt": "What is the product of all real solutions to |2x - 6| = 10?",
                    "options": ["A. -16", "B. -8", "C. 16", "D. 32"],
                    "correct_answer": "A",
                    "explanation": "2x - 6 = 10 => x = 8; 2x - 6 = -10 => x = -2. Product = 8 * (-2) = -16."
                },
                {
                    "id": "s3_q13", "type": "mcq", "skill": "Math — Completing the Square (Circles)",
                    "passage": "",
                    "prompt": "The circle x² - 6x + y² + 8y = 11 has radius r. What is the value of r?",
                    "options": ["A. 4", "B. 5", "C. 6", "D. 11"],
                    "correct_answer": "C",
                    "explanation": "(x - 3)² + (y + 4)² = 11 + 9 + 16 = 36 => r = sqrt(36) = 6."
                },
                {
                    "id": "s3_q14", "type": "mcq", "skill": "Math — Exponential Decay",
                    "passage": "",
                    "prompt": "A radioactive isotope has a half-life of 6 days. If a sample initially weighs 640 grams, how many grams remain after 24 days?",
                    "options": ["A. 20", "B. 40", "C. 80", "D. 160"],
                    "correct_answer": "B",
                    "explanation": "24 / 6 = 4 half-lives. 640 * (1/2)^4 = 640 / 16 = 40 grams."
                },
                {
                    "id": "s3_q15", "type": "mcq", "skill": "Math — Perpendicular Lines",
                    "passage": "",
                    "prompt": "Line m has equation 3x + 4y = 12. Line n is perpendicular to line m and passes through (0, 2). What is the equation of line n?",
                    "options": ["A. y = (4/3)x + 2", "B. y = (-4/3)x + 2", "C. y = (3/4)x + 2", "D. y = (-3/4)x + 2"],
                    "correct_answer": "A",
                    "explanation": "Line m has slope -3/4, so perpendicular slope is +4/3. With y-intercept 2: y = (4/3)x + 2."
                },
                {
                    "id": "s3_q16", "type": "mcq", "skill": "Math — Trigonometry (Complementary Angles)",
                    "passage": "",
                    "prompt": "In a right triangle, angles A and B are complementary (A + B = 90°). If sin(A) = 5/13, what is the value of cos(B)?",
                    "options": ["A. 5/13", "B. 12/13", "C. 5/12", "D. 13/12"],
                    "correct_answer": "A",
                    "explanation": "For complementary angles, cos(B) = cos(90° - A) = sin(A) = 5/13."
                },
                {
                    "id": "s3_q17", "type": "mcq", "skill": "Math — Polynomial Remainder Theorem",
                    "passage": "",
                    "prompt": "If P(x) = x³ - 4x² + kx - 6 is divisible by (x - 3), what is the value of k?",
                    "options": ["A. 3", "B. 5", "C. 7", "D. 9"],
                    "correct_answer": "B",
                    "explanation": "By Factor Theorem, P(3) = 0 => 27 - 36 + 3k - 6 = 0 => 3k = 15 => k = 5."
                },
                {
                    "id": "s3_q18", "type": "mcq", "skill": "Math — Nonlinear System",
                    "passage": "",
                    "prompt": "The parabola y = x² - 4x + 5 and the line y = x + 1 intersect at two points (x1, y1) and (x2, y2). What is |x1 - x2|?",
                    "options": ["A. 2", "B. 3", "C. 4", "D. 5"],
                    "correct_answer": "B",
                    "explanation": "x² - 4x + 5 = x + 1 => x² - 5x + 4 = 0 => (x - 1)(x - 4) = 0. |4 - 1| = 3."
                },
                {
                    "id": "s3_q19", "type": "mcq", "skill": "Math — Conditional Probability",
                    "passage": "In a class of 50 students, 30 play soccer, 20 play chess, and 10 play both.",
                    "prompt": "Given that a randomly chosen student plays soccer, what is the probability that the student also plays chess?",
                    "options": ["A. 1/5", "B. 1/3", "C. 1/2", "D. 2/3"],
                    "correct_answer": "B",
                    "explanation": "P(Chess | Soccer) = 10 / 30 = 1/3."
                },
                {
                    "id": "s3_q20", "type": "mcq", "skill": "Math — Arc Length & Radians",
                    "passage": "",
                    "prompt": "A circle has radius 12. What is the length of an arc intercepted by a central angle of 2π/3 radians?",
                    "options": ["A. 4π", "B. 6π", "C. 8π", "D. 16π"],
                    "correct_answer": "C",
                    "explanation": "Arc length s = r * θ = 12 * (2π/3) = 8π."
                }
            ]
        }
    ]
