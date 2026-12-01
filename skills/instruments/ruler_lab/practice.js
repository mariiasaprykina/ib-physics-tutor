(() => {

    const root = document.getElementById("guidedPractice");

    const randomInt = (min, max) =>
        min + Math.floor(
            Math.random() * (max - min + 1)
        );

    const state = {
        level: 1,
        task: null,
        attempts: 0,
        completed: 0,
        hintUsed: false,
        solved: false,
        zoom: 1
    };

    function generateTask() {

        const divisionsByLevel = {
            1: [10],
            2: [5],
            3: [1],
            4: [1, 2, 5, 10]
        };

        const divisions =
            divisionsByLevel[state.level];

        const d = divisions[
            randomInt(0, divisions.length - 1)
        ];

        const x1 = randomInt(
            1, Math.floor(35 / d)
        ) * d;

        const length = randomInt(
            Math.ceil(20 / d),
            Math.floor(65 / d)
        ) * d;

        const x2 = x1 + length;

        const result = RulerPhysics.measureObject({
            x1,
            x2,
            h: 0,
            eyeX: 50,
            eyeHeight: 100,
            division: d
        });

        return {
            x1,
            x2,
            division: d,
            length: result.measuredLength,
            uncertainty: result.lengthUncertainty,
            percentage: result.percentageUncertainty
        };
    }

    function drawInstrument() {

        const q = state.task;

        const S = 8;
        const start = 50;
        const X = mm => start + mm * S;

        let html = `
            <rect width="900" height="230"
                  rx="12" fill="#F6F7F2"/>

            <rect x="30" y="35"
                  width="840" height="175"
                  rx="5"
                  fill="#EBDDB6"
                  stroke="#A99A72"/>
        `;

        for (
            let mm = 0;
            mm <= 100;
            mm += q.division
        ) {

            const height = mm % 10 === 0
                ? 45
                : mm % 5 === 0
                    ? 32 : 20;

            html += `
                <line x1="${X(mm)}" y1="35"
                      x2="${X(mm)}"
                      y2="${35 + height}"
                      stroke="#202420"
                      stroke-width="1.2"/>
            `;

            if (mm % 10 === 0) {

                html += `
                    <text x="${X(mm)}"
                          y="105"
                          font-size="18"
                          text-anchor="middle"
                          fill="#202420">
                        ${mm / 10}
                    </text>
                `;
            }
        }

        html += `
            <rect x="${X(q.x1)}"
                  y="125"
                  width="${q.length * S}"
                  height="55"
                  fill="#A4C92A"
                  stroke="#587A16"
                  stroke-width="1.5"/>

            <text x="850" y="195"
                  text-anchor="end"
                  font-size="15"
                  fill="#687064">cm</text>
        `;

        const svg = document.getElementById(
            "practiceScene"
        );

        svg.innerHTML = html;

        svg.style.width =
            (state.zoom * 100) + "%";
    }

    function field(id, label) {

        return `
            <div class="practice-field">
                <label for="${id}">
                    ${label}
                </label>

                <input id="${id}"
                       type="number"
                       step="any"
                       placeholder="Enter answer">

                <small id="${id}Feedback"></small>
            </div>
        `;
    }

    function render() {

        const q = state.task;

        let fields = field(
            "practiceX1",
            "Initial reading x₁ (mm)"
        );

        fields += field(
            "practiceX2",
            "Final reading x₂ (mm)"
        );

        if (state.level >= 2) {

            fields += field(
                "practiceLength",
                "Length L (mm)"
            );
        }

        if (state.level >= 3) {

            fields += field(
                "practiceUncertainty",
                "Length rounding bound (mm)"
            );

            fields += field(
                "practicePercentage",
                "Percentage rounding bound (%)"
            );
        }

        root.innerHTML = `

            <div class="practice-header">

                <div class="eyebrow">
                    SCIENCEHUB · GUIDED PRACTICE
                </div>

                <h2>Measure the object</h2>

                <p>
                    Read the scale and enter
                    your answers.
                </p>

            </div>

            <div class="practice-content">

                <div class="practice-levels">

                    <button data-level="1">
                        01 · Reading
                    </button>

                    <button data-level="2">
                        02 · Measurement
                    </button>

                    <button data-level="3">
                        03 · Uncertainty
                    </button>

                </div>

                <div class="practice-info">

                    Scale division:
                    <b>${q.division} mm</b>

                    <span>
                        Completed: ${state.completed}
                    </span>

                </div>

                <div class="practice-viewport">

                    <svg id="practiceScene"
                         viewBox="0 0 900 230">
                    </svg>

                </div>

                <label>
                    Magnification
                    <span id="practiceZoomValue">
                        1×
                    </span>
                </label>

                <input id="practiceZoom"
                       type="range"
                       min="1"
                       max="3"
                       step="0.1"
                       value="1">

                <p class="practice-instruction">
                    Read to the nearest scale division.
                    Enter all lengths in millimetres.
                    For percentage answers, round
                    to two decimal places.
                </p>

                <div class="practice-fields">
                    ${fields}
                </div>

                <div id="practiceFeedback"
                     aria-live="polite">
                </div>

                <div id="practiceHint"
                     class="practice-hint"
                     hidden>
                </div>

                <div class="practice-actions">

                    <button id="practiceCheck"
                            class="primary">
                        Check answers
                    </button>

                    <button id="practiceShowHint">
                        Get a hint
                    </button>

                    <button id="practiceNext">
                        Next task
                    </button>

                </div>

            </div>
        `;

        drawInstrument();

        root.querySelectorAll("[data-level]")
            .forEach(button => {

                const level = Number(
                    button.dataset.level
                );

                button.classList.toggle(
                    "active",
                    level === state.level
                );

                button.addEventListener(
                    "click",
                    () => {

                        state.level = level;

                        nextTask();
                    }
                );
            });

        document.getElementById("practiceCheck")
            .addEventListener("click", checkAnswers);

        document.getElementById("practiceShowHint")
            .addEventListener("click", showHint);

        document.getElementById("practiceNext")
            .addEventListener("click", nextTask);

        document.getElementById("practiceZoom")
            .addEventListener("input", event => {

                state.zoom = Number(
                    event.target.value
                );

                document.getElementById(
                    "practiceZoomValue"
                ).textContent =
                    state.zoom.toFixed(1) + "×";

                drawInstrument();
            });
    }

    function checkAnswers() {

        if (state.solved) return;

        const q = state.task;

        const answers = [
            ["practiceX1", q.x1],
            ["practiceX2", q.x2]
        ];

        if (state.level >= 2) {

            answers.push([
                "practiceLength",
                q.length
            ]);
        }

        if (state.level >= 3) {

            answers.push([
                "practiceUncertainty",
                q.uncertainty
            ]);

            answers.push([
                "practicePercentage",
                q.percentage
            ]);
        }

        const feedback = document.getElementById(
            "practiceFeedback"
        );

        const empty = answers.some(([id]) =>
            document.getElementById(id).value === ""
        );

        if (empty) {

            feedback.textContent =
                "Please complete all fields.";

            return;
        }

        state.attempts++;

        let correctCount = 0;

        for (const [id, expected] of answers) {

            const input = document.getElementById(id);

            const value = Number(input.value);

            const tolerance =
                id === "practicePercentage"
                    ? 0.005001 : 1e-9;

            const correct =
                Number.isFinite(value) &&
                Math.abs(value - expected) < tolerance;

            const message = document.getElementById(
                id + "Feedback"
            );

            input.classList.toggle(
                "correct-input", correct
            );

            input.classList.toggle(
                "incorrect-input", !correct
            );

            message.textContent = correct
                ? "Correct"
                : "Try again";

            message.style.color = correct
                ? "#47731B"
                : "#B45309";

            if (correct) correctCount++;
        }

        if (correctCount === answers.length) {

            state.solved = true;
            state.completed++;

            feedback.innerHTML = `
                <div class="practice-success">
                    All answers are correct!<br>
                    Attempts: ${state.attempts}<br>
                    Hint used:
                    ${state.hintUsed ? "Yes" : "No"}
                </div>
            `;

            document.getElementById(
                "practiceCheck"
            ).disabled = true;

            for (const [id] of answers) {

                document.getElementById(id)
                    .disabled = true;
            }

        } else {

            feedback.textContent =
                correctCount + " of " +
                answers.length +
                " answers correct. Try again.";
        }
    }

    function showHint() {

        state.hintUsed = true;

        const hint = document.getElementById(
            "practiceHint"
        );

        let html = `
            <b>Hint</b>

            <p>
                The ruler is labelled in centimetres.
                Convert the readings to millimetres.
            </p>

            <div class="hint-formula">
                1\\,\\mathrm{cm}=10\\,\\mathrm{mm}
            </div>
        `;

        if (state.level >= 2) {

            html += `
                <div class="hint-formula">
                    L=x_2-x_1
                </div>
            `;
        }

        if (state.level >= 3) {

            html += `
                <p>
                    Assume each reading is rounded
                    to the nearest division.
                    Add the two rounding bounds.
                </p>

                <div class="hint-formula">
                    \\Delta L=\\frac{d}{2}+\\frac{d}{2}
                </div>

                <div class="hint-formula">
                    \\varepsilon_L=
                    \\frac{\\Delta L}{|L|}
                    \\cdot100\\%
                </div>
            `;
        }

        hint.innerHTML = html;
        hint.hidden = false;

        if (window.katex) {

            hint.querySelectorAll(".hint-formula")
                .forEach(element => {

                    katex.render(
                        element.textContent.trim(),
                        element,
                        {
                            displayMode: true,
                            throwOnError: false
                        }
                    );
                });
        }
    }

    function nextTask() {

        state.task = generateTask();
        state.attempts = 0;
        state.hintUsed = false;
        state.solved = false;
        state.zoom = 1;

        render();
    }

    nextTask();

})();
