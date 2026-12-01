(() => {
    const root = document.getElementById(
        "parallaxInvestigation"
    );

    if (!root) return;

    const state = {
        H: 100,
        h: 10,
        eyeX: 75,
        x1: 40,
        x2: 100,
        division: 1
    };

    root.innerHTML = `
        <div class="practice-header">
            <div class="eyebrow">
                SCIENCEHUB · LEVEL 04
            </div>
            <h2>Parallax investigation</h2>
            <p>Investigate systematic measurement errors.</p>
        </div>

        <div class="practice-content">

            <svg id="invScene"
                 viewBox="0 0 900 600">
            </svg>

            <div class="controls">
                <div class="control">
                    <label>Eye height: <span id="invHLabel"></span></label>
                    <input id="invH" type="range"
                           min="60" max="200"
                           step="10" value="100">
                </div>

                <div class="control">
                    <label>Object thickness: <span id="invhLabel"></span></label>
                    <input id="invh" type="range"
                           min="0" max="20"
                           step="1" value="10">
                </div>

                <div class="control">
                    <label>Eye position: <span id="invEyeLabel"></span></label>
                    <input id="invEye" type="range"
                           min="40" max="110"
                           step="1" value="75">
                </div>

                <div class="control">
                    <label>Scale division</label>
                    <select id="invDivision">
                        <option value="1">1 mm</option>
                        <option value="2">2 mm</option>
                        <option value="5">5 mm</option>
                        <option value="10">10 mm</option>
                    </select>
                </div>
            </div>

            <p id="invQuestion"></p>

            <div class="practice-fields">
                <div class="practice-field">
                    <label>Apparent length before rounding (mm)</label>
                    <input id="invLength" type="number" step="any">
                </div>

                <div class="practice-field">
                    <label>Parallax length error (mm)</label>
                    <input id="invError" type="number" step="any">
                </div>

                <div class="practice-field">
                    <label>Length rounding bound (mm)</label>
                    <input id="invBound" type="number" step="any">
                </div>
            </div>

            <div class="practice-actions">
                <button id="invCheck" class="primary">
                    Check answers
                </button>
                <button id="invHint">Get a hint</button>
                <button id="invNext">New investigation</button>
            </div>

            <div id="invFeedback" aria-live="polite"></div>

            <div id="invHintBox"
                 class="practice-hint" hidden>
            </div>
        </div>
    `;

    const $ = id => document.getElementById(id);

    function calculate() {
        return RulerPhysics.measureObject({
            x1: state.x1,
            x2: state.x2,
            h: state.h,
            eyeX: state.eyeX,
            eyeHeight: state.H,
            division: state.division
        });
    }

    function draw() {
        const m = calculate();

        const S = 2.3;
        const X = x => 270 + x * S;
        const Y = z => 510 - z * S;

        const ex = X(state.eyeX);
        const ey = Y(state.H);

        let html = `
            <rect width="900" height="600"
                  rx="12" fill="#F6F7F2"/>

            <rect x="${X(0)-12}" y="510"
                  width="${150*S+24}" height="75"
                  rx="4" fill="#EBDDB6"
                  stroke="#A99A72"/>
        `;

        for (let mm = 0; mm <= 150;
             mm += state.division) {

            const x = X(mm);

            const tick = mm % 10 === 0
                ? 30 : mm % 5 === 0 ? 22 : 12;

            html += `
                <line x1="${x}" y1="510"
                      x2="${x}" y2="${510+tick}"
                      stroke="#202420"/>
            `;

            if (mm % 10 === 0) {
                html += `
                    <text x="${x}" y="560"
                          font-size="12"
                          text-anchor="middle">
                        ${mm/10}
                    </text>
                `;
            }
        }

        html += `
            <rect x="${X(state.x1)}"
                  y="${Y(state.h)}"
                  width="${m.trueLength*S}"
                  height="${Math.max(state.h*S,1)}"
                  fill="#A4C92A"
                  stroke="#587A16"/>
        `;

        for (const [x,p] of [
            [state.x1,m.apparent1],
            [state.x2,m.apparent2]
        ]) {

            html += `
                <line x1="${ex}" y1="${ey}"
                      x2="${X(x)}" y2="${Y(state.h)}"
                      stroke="#B86D25"
                      stroke-width="2"/>

                <line x1="${X(x)}" y1="${Y(state.h)}"
                      x2="${X(p)}" y2="510"
                      stroke="#B86D25"
                      stroke-width="2"
                      stroke-dasharray="5 4"/>

                <line x1="${X(x)}"
                      y1="${Y(state.h)-30}"
                      x2="${X(x)}" y2="510"
                      stroke="#687064"
                      stroke-dasharray="3 4"/>
            `;

            if (p >= 0 && p <= 150) {
                html += `
                    <circle cx="${X(p)}"
                            cy="510" r="4"
                            fill="#B86D25"/>
                `;
            }
        }

        html += `
            <g transform="translate(${ex},${ey})">
                <path d="M-24 0 Q0 -20 24 0 Q0 20 -24 0Z"
                      fill="white" stroke="#687064"/>
                <circle r="8" fill="#8BA45A"/>
                <circle r="3" fill="#202420"/>
            </g>

            <text x="25" y="30" font-size="16">
                Side view
            </text>

            <text x="${X(150)}" y="580"
                  font-size="13" text-anchor="end">
                cm
            </text>
        `;

        $("invScene").innerHTML = html;

        $("invHLabel").textContent = state.H + " mm";
        $("invhLabel").textContent = state.h + " mm";
        $("invEyeLabel").textContent = state.eyeX + " mm";

        $("invQuestion").textContent =
            "True length: " + m.trueLength +
            " mm. Calculate the apparent length, " +
            "parallax error and worst-case rounding bound. " +
            "Round answers to two decimal places.";

        const valid =
            m.apparent1 >= 0 &&
            m.apparent2 <= 150;

        $("invCheck").disabled = !valid;

        if (!valid) {
            $("invFeedback").textContent =
                "Projected edge outside the scale. " +
                "Adjust the viewing geometry.";
        }
    }

    function resetAnswers() {
        for (const id of [
            "invLength", "invError", "invBound"
        ]) {
            $(id).value = "";
            $(id).classList.remove(
                "correct-input",
                "incorrect-input"
            );
        }

        $("invFeedback").textContent = "";
        $("invHintBox").hidden = true;
    }

    $("invCheck").onclick = () => {
        const m = calculate();

        const answers = [
            ["invLength",m.apparentLength],
            ["invError",m.parallaxLengthError],
            ["invBound",m.lengthUncertainty]
        ];

        if (answers.some(([id]) => $(id).value === "")) {
            $("invFeedback").textContent =
                "Complete all fields.";
            return;
        }

        let correctCount = 0;

        for (const [id,expected] of answers) {
            const correct =
                Math.abs(Number($(id).value)-expected)
                < 0.005001;

            $(id).classList.toggle(
                "correct-input",correct
            );

            $(id).classList.toggle(
                "incorrect-input",!correct
            );

            if (correct) correctCount++;
        }

        $("invFeedback").textContent =
            correctCount === 3
                ? "All answers are correct!"
                : correctCount + " of 3 answers correct.";
    };

    $("invHint").onclick = () => {
        const box = $("invHintBox");

        box.hidden = false;

        box.innerHTML = `
            <b>Hint</b>
            <p>Use similar triangles.</p>

            <div class="hint-formula">
                L'=\\frac{LH}{H-h}
            </div>

            <div class="hint-formula">
                \\delta L=L'-L
            </div>

            <div class="hint-formula">
                \\Delta L=\\frac{d}{2}+\\frac{d}{2}
            </div>
        `;

        if (window.katex) {
            box.querySelectorAll(".hint-formula")
                .forEach(el => {
                    katex.render(
                        el.textContent.trim(),
                        el,
                        {
                            displayMode: true,
                            throwOnError: false
                        }
                    );
                });
        }
    };

    const controls = {
        invH: "H",
        invh: "h",
        invEye: "eyeX",
        invDivision: "division"
    };

    for (const [id,key] of Object.entries(controls)) {
        $(id).addEventListener("input",event => {
            state[key] = Number(event.target.value);
            resetAnswers();
            draw();
        });
    }

    $("invNext").onclick = () => {
        state.x1 = 40 + Math.floor(Math.random()*11);
        state.x2 = state.x1 +
            20 + Math.floor(Math.random()*41);

        resetAnswers();
        draw();
    };

    draw();
})();
