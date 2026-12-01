const scene = document.getElementById("scene");
const viewport = document.getElementById("viewport");

const S = 5;
const RULER_LENGTH = 150;

const defaults = {
    mode: "scale",
    rulerX: 100,
    objectX: 250,
    length: 63,
    division: 1,
    zoom: 1,
    guides: true,
    eyeX: 75,
    eyeHeight: 100,
    thickness: 8,
    reveal: false
};

const state = {...defaults};

let dragging = null;

const $ = id => document.getElementById(id);

const clamp = (x, min, max) =>
    Math.max(min, Math.min(max, x));

const fmt = x => Number(x).toFixed(2);

function coordinates() {

    const x1 =
        (state.objectX - state.rulerX) / S;

    return {
        x1,
        x2: x1 + state.length
    };
}

function drawRuler(x, y, scale, height) {

    const width = RULER_LENGTH * scale;

    let html = `
        <g transform="translate(${x},${y})"
           data-drag="rulerX"
           class="draggable">

        <rect x="-12" y="0"
              width="${width + 24}"
              height="${height}"
              rx="4"
              fill="#EBDDB6"
              stroke="#A99A72"/>
    `;

    for (let mm = 0;
         mm <= RULER_LENGTH;
         mm += state.division) {

        const xx = mm * scale;

        const tick = mm % 10 === 0
            ? 38
            : mm % 5 === 0
                ? 27 : 16;

        html += `
            <line x1="${xx}" y1="0"
                  x2="${xx}" y2="${tick}"
                  stroke="#202420"
                  stroke-width="1"/>
        `;

        if (mm % 10 === 0) {

            html += `
                <text x="${xx}" y="57"
                      text-anchor="middle"
                      font-size="15"
                      fill="#202420">
                    ${mm / 10}
                </text>
            `;
        }
    }

    html += `
        <text x="${width / 2}"
              y="${height - 10}"
              text-anchor="middle"
              font-size="12"
              fill="#687064">cm</text>
        </g>
    `;

    return html;
}

function drawTopView() {

    scene.setAttribute(
        "viewBox", "0 0 1000 340"
    );

    const y = 95;

    const left = state.objectX;
    const right = left + state.length * S;

    let html = drawRuler(
        state.rulerX, y, S, 170
    );

    html += `
        <g transform="translate(${left},${y + 90})"
           data-drag="objectX"
           class="draggable">

            <rect width="${state.length * S}"
                  height="55"
                  rx="3"
                  fill="#A4C92A"
                  stroke="#587A16"/>

            <rect x="4" y="4"
                  width="${state.length * S - 8}"
                  height="7"
                  fill="white"
                  opacity=".25"/>
        </g>
    `;

    if (state.guides) {

        for (const x of [left, right]) {

            html += `
                <line x1="${x}" y1="${y}"
                      x2="${x}" y2="${y + 90}"
                      stroke="#425C24"
                      stroke-dasharray="5 4"
                      pointer-events="none"/>
            `;
        }
    }

    html += `
        <text x="30" y="35"
              font-size="17"
              fill="#687064">
            Top view
        </text>
    `;

    return html;
}

function drawSideView() {

    const scale = 3;

    const base = 660;

    scene.setAttribute(
        "viewBox", "0 0 1000 770"
    );

    const {x1, x2} = coordinates();

    const h = state.thickness;
    const H = state.eyeHeight;

    const X = x => 275 + x * scale;
    const Y = z => base - z * scale;

    const p1 = RulerPhysics.projectEdge(
        x1, h, state.eyeX, H
    );

    const p2 = RulerPhysics.projectEdge(
        x2, h, state.eyeX, H
    );

    const ex = X(state.eyeX);
    const ey = Y(H);

    let html = drawRuler(
        X(0), base, scale, 80
    );

    html += `
        <rect x="${X(x1)}"
              y="${Y(h)}"
              width="${state.length * scale}"
              height="${Math.max(h * scale, 1)}"
              fill="#A4C92A"
              stroke="#587A16"/>
    `;

    for (const [x, p] of [
        [x1, p1],
        [x2, p2]
    ]) {

        html += `
            <line x1="${ex}" y1="${ey}"
                  x2="${X(p)}" y2="${base}"
                  stroke="#B86D25"
                  stroke-width="2"/>

            <circle cx="${X(x)}"
                    cy="${Y(h)}"
                    r="4" fill="#202420"/>
        `;

        if (state.guides) {

            html += `
                <line x1="${X(x)}"
                      y1="${Y(h) - 65}"
                      x2="${X(x)}"
                      y2="${base}"
                      stroke="#64748B"
                      stroke-dasharray="5 4"/>
            `;
        }

        if (p >= 0 && p <= RULER_LENGTH) {

            html += `
                <circle cx="${X(p)}"
                        cy="${base}"
                        r="5"
                        fill="#B86D25"/>
            `;
        }
    }

    html += `
        <g transform="translate(${ex},${ey})"
           data-drag="eyeX"
           class="draggable">

            <path d="M-25 0
                     Q0 -21 25 0
                     Q0 21 -25 0Z"
                  fill="white"
                  stroke="#687064"
                  stroke-width="2"/>

            <circle r="9" fill="#8BA45A"/>
            <circle r="4" fill="#202420"/>
        </g>

        <line x1="210" y1="${ey}"
              x2="210" y2="${base}"
              stroke="#687064"/>

        <text x="190"
              y="${(ey + base) / 2}"
              font-size="19"
              fill="#687064">H</text>

        <text x="30" y="35"
              font-size="17"
              fill="#687064">
            Side view
        </text>
    `;

    if (h > 0) {

        html += `
            <line x1="${X(x2) + 35}"
                  y1="${Y(h)}"
                  x2="${X(x2) + 35}"
                  y2="${base}"
                  stroke="#687064"/>

            <text x="${X(x2) + 43}"
                  y="${Y(h / 2)}"
                  font-size="18"
                  fill="#687064">h</text>
        `;
    }

    return html;
}

function metric(title, value) {

    return `
        <div class="metric">
            <span>${title}</span>
            <strong>${value}</strong>
        </div>
    `;
}

function drawResults() {

    const results = $("results");

    results.hidden = !state.reveal;

    if (!state.reveal) return;

    const {x1, x2} = coordinates();

    const parallax =
        state.mode === "parallax";

    const m = RulerPhysics.measureObject({
        x1,
        x2,
        h: parallax ? state.thickness : 0,
        eyeX: state.eyeX,
        eyeHeight: state.eyeHeight,
        division: state.division
    });

    if (
        m.apparent1 < 0 ||
        m.apparent2 > RULER_LENGTH
    ) {

        results.innerHTML = `
            <p>
                A projected edge is outside
                the measuring scale.
                Adjust the instrument.
            </p>
        `;

        return;
    }

    let html =
        metric("First reading", m.reading1 + " mm") +
        metric("Second reading", m.reading2 + " mm") +
        metric("True length", fmt(m.trueLength) + " mm") +
        metric("Measured length", m.measuredLength + " mm");

    if (parallax) {

        html +=
            metric(
                "Apparent length",
                fmt(m.apparentLength) + " mm"
            ) +
            metric(
                "Parallax length error",
                fmt(m.parallaxLengthError) + " mm"
            ) +
            metric(
                "Left viewing angle",
                fmt(m.angle1) + "°"
            ) +
            metric(
                "Right viewing angle",
                fmt(m.angle2) + "°"
            );
    }

    if (state.mode === "uncertainty") {

        html +=
            metric(
                "Reading rounding bound",
                "±" + m.readingUncertainty + " mm"
            ) +
            metric(
                "Length rounding bound",
                "±" + m.lengthUncertainty + " mm"
            ) +
            metric(
                "Relative rounding bound",
                m.percentageUncertainty === null
                    ? "Undefined"
                    : fmt(m.percentageUncertainty) + "%"
            );
    }

    results.innerHTML = html;
}

const theory = {

    scale: `
        <h3>Reading a ruler</h3>

        <p>
            Determine the position of each end
            of the object using the scale.
        </p>

        <div class="formula">
            L=x_2-x_1
        </div>

        <p>
            The object does not have to start
            at the zero mark.
        </p>

        <div class="question">
            <b>Investigate</b><br>
            Move the object along the ruler.
            Does its length change?
        </div>
    `,

    parallax: `
        <h3>Parallax error</h3>

        <p>
            The apparent position of an edge
            depends on the observer's position
            when the edge lies above the scale.
        </p>

        <div class="formula">
            \\delta x=h\\tan\\theta
        </div>

        <p>
            θ is the signed viewing angle
            relative to the normal.
        </p>

        <div class="formula">
            L'=\\frac{LH}{H-h}
        </div>

        <p>
            This expression applies to two
            equally elevated edges projected
            from one fixed observation point.
        </p>

        <p>
            To minimise parallax in practice,
            observe each edge separately
            from directly above it.
        </p>

        <div class="question">
            <b>Investigate</b><br>
            Move the eye horizontally.
            Then change its height.
            Compare the two effects.
        </div>
    `,

    uncertainty: `
        <h3>Measurement uncertainty</h3>

        <p>
            In this simulation, readings are
            rounded to the nearest scale division.
        </p>

        <div class="formula">
            \\Delta x=\\frac{d}{2}
        </div>

        <p>
            For two rounded readings,
            the worst-case rounding bound is:
        </p>

        <div class="formula">
            \\Delta L=\\Delta x_1+\\Delta x_2=d
        </div>

        <div class="formula">
            \\varepsilon_L=\\frac{\\Delta L}{|L|}\\cdot100\\%
        </div>

        <p>
            These bounds describe rounding only,
            not every source of measurement
            uncertainty.
        </p>

        <div class="question">
            <b>Investigate</b><br>
            Does magnification change the
            physical scale division?
        </div>
    `
};

function render() {

    const side = state.mode === "parallax";

    viewport.innerHTML = side
        ? drawSideView()
        : drawTopView();

    const cy = side ? 385 : 170;

    viewport.setAttribute(
        "transform",
        `translate(500,${cy})
         scale(${state.zoom})
         translate(-500,-${cy})`
    );

    $("theory").innerHTML = theory[state.mode];

    if (window.katex) {

        $("theory")
            .querySelectorAll(".formula")
            .forEach(element => {

                const latex =
                    element.textContent.trim();

                katex.render(latex, element, {
                    displayMode: true,
                    throwOnError: false
                });

            });
    }


    $("eyeValue").textContent =
        state.eyeX + " mm";

    $("heightValue").textContent =
        state.eyeHeight + " mm";

    $("thicknessValue").textContent =
        state.thickness + " mm";

    $("zoomValue").textContent =
        state.zoom.toFixed(1) + "×";

    document.querySelectorAll(".parallax-only")
        .forEach(el => el.hidden = !side);

    document.querySelectorAll("[data-mode]")
        .forEach(el => {
            el.classList.toggle(
                "active",
                el.dataset.mode === state.mode
            );
        });

    $("reveal").textContent = state.reveal
        ? "Hide results"
        : "Show results";

    drawResults();
}

function pointerPosition(event) {

    const point = scene.createSVGPoint();

    point.x = event.clientX;
    point.y = event.clientY;

    return point.matrixTransform(
        viewport.getScreenCTM().inverse()
    );
}

scene.addEventListener("pointerdown", event => {

    const target = event.target.closest("[data-drag]");

    if (!target || event.button !== 0) return;

    const key = target.dataset.drag;

    if (
        state.mode === "parallax" &&
        key !== "eyeX"
    ) return;

    const point = pointerPosition(event);

    dragging = {
        key,
        id: event.pointerId,
        offset: key === "eyeX"
            ? point.x - (275 + state.eyeX * 3)
            : point.x - state[key]
    };

    scene.setPointerCapture(event.pointerId);

    event.preventDefault();
});

scene.addEventListener("pointermove", event => {

    if (
        !dragging ||
        event.pointerId !== dragging.id
    ) return;

    const point = pointerPosition(event);

    const position = point.x - dragging.offset;

    if (dragging.key === "eyeX") {

        state.eyeX = clamp(
            Math.round((position - 275) / 3),
            0, 150
        );

        $("eyeX").value = state.eyeX;

    } else if (dragging.key === "objectX") {

        state.objectX = clamp(
            position,
            state.rulerX,
            state.rulerX +
                (RULER_LENGTH - state.length) * S
        );

    } else {

        const min = Math.max(
            20,
            state.objectX +
                state.length * S -
                RULER_LENGTH * S
        );

        const max = Math.min(
            230,
            state.objectX
        );

        state.rulerX = clamp(
            position, min, max
        );
    }

    render();
});

function stopDrag() {
    dragging = null;
}

scene.addEventListener("pointerup", stopDrag);
scene.addEventListener("pointercancel", stopDrag);
scene.addEventListener("lostpointercapture", stopDrag);

document.querySelectorAll("[data-mode]")
    .forEach(button => {

        button.addEventListener("click", () => {

            state.mode = button.dataset.mode;
            state.zoom = 1;
            state.reveal = false;

            $("zoom").value = 1;

            render();
        });
    });

for (const key of [
    "division",
    "zoom",
    "eyeX",
    "eyeHeight",
    "thickness"
]) {

    $(key).addEventListener("input", event => {

        state[key] = Number(event.target.value);

        render();
    });
}

$("showGuides").addEventListener("change", event => {

    state.guides = event.target.checked;

    render();
});

$("newObject").addEventListener("click", () => {

    state.length =
        15 + Math.floor(Math.random() * 86);

    state.objectX = state.rulerX + 100;

    state.reveal = false;

    render();
});

$("reveal").addEventListener("click", () => {

    state.reveal = !state.reveal;

    render();
});

$("reset").addEventListener("click", () => {

    const mode = state.mode;

    Object.assign(state, defaults, {mode});

    for (const key of [
        "division",
        "zoom",
        "eyeX",
        "eyeHeight",
        "thickness"
    ]) {

        $(key).value = state[key];
    }

    $("showGuides").checked = state.guides;

    render();
});

render();


document.getElementById("recordObservation")
    .addEventListener("click", () => {

        const {x1, x2} = coordinates();

        const parameters = {
            x1,
            x2,
            h: state.mode === "parallax"
                ? state.thickness : 0,
            eyeX: state.eyeX,
            eyeHeight: state.eyeHeight,
            division: state.division
        };

        const results =
            RulerPhysics.measureObject(parameters);

        if (
            results.apparent1 < 0 ||
            results.apparent2 > RULER_LENGTH
        ) {

            ScienceHubBridge.status(
                "Adjust the object: projected edge "
                + "outside measuring scale.",
                "#B45309"
            );

            return;

        }

        ScienceHubBridge.record({
            mode: state.mode,
            parameters,
            results
        });

    });
